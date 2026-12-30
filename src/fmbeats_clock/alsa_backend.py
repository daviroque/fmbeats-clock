"""ALSA sequencer backend with kernel-scheduled MIDI clock events."""
from __future__ import annotations
import ctypes, ctypes.util, errno, threading, time
from ctypes import POINTER, Structure, Union, byref, c_char_p, c_int, c_uint, c_uint8

OPEN_DUPLEX, NONBLOCK = 3, 1
PORT_READ, PORT_WRITE = 1, 2
SUBS_READ, SUBS_WRITE = 32, 64
PORT_MIDI_GENERIC, PORT_APPLICATION = 2, 1 << 20
QUEUE_DIRECT, ADDR_SUBSCRIBERS = 253, 254
TIME_STAMP_REAL = 1
EVENT_START, EVENT_CONTINUE, EVENT_STOP, EVENT_CLOCK, EVENT_CONTROLLER = 30, 31, 32, 36, 10
REMOVE_OUTPUT, REMOVE_TAG_MATCH, CLOCK_TAG = 2, 0x200, 1

class Seq(Structure): pass
SeqP = POINTER(Seq)
class Addr(Structure):
    _fields_ = [("client", c_uint8), ("port", c_uint8)]
class RealTime(Structure):
    _fields_ = [("tv_sec", c_uint), ("tv_nsec", c_uint)]
class EventCtrl(Structure):
    _fields_ = [("channel", c_uint8), ("unused", c_uint8 * 3), ("param", c_uint), ("value", c_int)]
class EventData(Union):
    _fields_ = [("control", EventCtrl), ("raw8", c_uint8 * 12)]
class Event(Structure):
    _fields_ = [("type", c_uint8), ("flags", c_uint8), ("tag", c_uint8), ("queue", c_uint8),
                ("time", c_uint8 * 8), ("source", Addr), ("dest", Addr),
                ("data", EventData), ("_pad", c_uint8 * 36)]
class ClientInfo(Structure): pass
class PortInfo(Structure): pass
class RemoveEvents(Structure): pass
ClientInfoP, PortInfoP, RemoveEventsP = POINTER(ClientInfo), POINTER(PortInfo), POINTER(RemoveEvents)

def bind(lib, name, result, *args):
    fn = getattr(lib, name); fn.restype = result; fn.argtypes = args
    return fn

class AlsaQueueBackend:
    """One ALSA client/queue, connected to at most four hardware output ports."""
    def __init__(self, max_outputs=4):
        path = ctypes.util.find_library("asound")
        if not path: raise RuntimeError("libasound not found")
        L = self.lib = ctypes.CDLL(path)
        self.open = bind(L,"snd_seq_open",c_int,POINTER(SeqP),c_char_p,c_int,c_int)
        self.close_fn = bind(L,"snd_seq_close",c_int,SeqP)
        self.set_name = bind(L,"snd_seq_set_client_name",c_int,SeqP,c_char_p)
        self.client_id_fn = bind(L,"snd_seq_client_id",c_int,SeqP)
        self.create_port = bind(L,"snd_seq_create_simple_port",c_int,SeqP,c_char_p,c_uint,c_uint)
        self.alloc_queue = bind(L,"snd_seq_alloc_named_queue",c_int,SeqP,c_char_p)
        self.free_queue = bind(L,"snd_seq_free_queue",c_int,SeqP,c_int)
        self.control_queue = bind(L,"snd_seq_control_queue",c_int,SeqP,c_int,c_int,c_int,POINTER(Event))
        self.output = bind(L,"snd_seq_event_output",c_int,SeqP,POINTER(Event))
        self.output_direct = bind(L,"snd_seq_event_output_direct",c_int,SeqP,POINTER(Event))
        self.drain = bind(L,"snd_seq_drain_output",c_int,SeqP)
        self.connect_to = bind(L,"snd_seq_connect_to",c_int,SeqP,c_int,c_int,c_int)
        self.disconnect_to = bind(L,"snd_seq_disconnect_to",c_int,SeqP,c_int,c_int,c_int)
        self.ci_malloc = bind(L,"snd_seq_client_info_malloc",c_int,POINTER(ClientInfoP))
        self.ci_free = bind(L,"snd_seq_client_info_free",None,ClientInfoP)
        self.ci_set = bind(L,"snd_seq_client_info_set_client",None,ClientInfoP,c_int)
        self.ci_id = bind(L,"snd_seq_client_info_get_client",c_int,ClientInfoP)
        self.ci_type = bind(L,"snd_seq_client_info_get_type",c_int,ClientInfoP)
        self.ci_name = bind(L,"snd_seq_client_info_get_name",c_char_p,ClientInfoP)
        self.ci_next = bind(L,"snd_seq_query_next_client",c_int,SeqP,ClientInfoP)
        self.pi_malloc = bind(L,"snd_seq_port_info_malloc",c_int,POINTER(PortInfoP))
        self.pi_free = bind(L,"snd_seq_port_info_free",None,PortInfoP)
        self.pi_set_client = bind(L,"snd_seq_port_info_set_client",None,PortInfoP,c_int)
        self.pi_set_port = bind(L,"snd_seq_port_info_set_port",None,PortInfoP,c_int)
        self.pi_id = bind(L,"snd_seq_port_info_get_port",c_int,PortInfoP)
        self.pi_name = bind(L,"snd_seq_port_info_get_name",c_char_p,PortInfoP)
        self.pi_caps = bind(L,"snd_seq_port_info_get_capability",c_uint,PortInfoP)
        self.pi_next = bind(L,"snd_seq_query_next_port",c_int,SeqP,PortInfoP)
        self.rm_malloc = bind(L,"snd_seq_remove_events_malloc",c_int,POINTER(RemoveEventsP))
        self.rm_free = bind(L,"snd_seq_remove_events_free",None,RemoveEventsP)
        self.rm_cond = bind(L,"snd_seq_remove_events_set_condition",None,RemoveEventsP,c_uint)
        self.rm_tag = bind(L,"snd_seq_remove_events_set_tag",None,RemoveEventsP,c_int)
        self.rm_queue = bind(L,"snd_seq_remove_events_set_queue",None,RemoveEventsP,c_int)
        self.rm_events = bind(L,"snd_seq_remove_events",c_int,SeqP,RemoveEventsP)
        self.handle, self.lock = SeqP(), threading.RLock()
        self.max_outputs, self.outputs, self.closed = max_outputs, {}, False
        self.scan_lock = threading.Lock()
        self._check(self.open(byref(self.handle),b"default",OPEN_DUPLEX,NONBLOCK),"open sequencer")
        self._check(self.set_name(self.handle,b"FMBEATS CLOCK"),"set client name")
        self.client_id = self.client_id_fn(self.handle)
        self.port_id = self.create_port(self.handle,b"CLOCK OUT",PORT_READ|SUBS_READ,
                                        PORT_MIDI_GENERIC|PORT_APPLICATION)
        self._check(self.port_id,"create output port")
        self.queue_id = self.alloc_queue(self.handle,b"fmbeats-clock")
        self._check(self.queue_id,"allocate queue")
        self._check(self.control_queue(self.handle,self.queue_id,EVENT_START,0,None),"start queue")
        self._check(self.drain(self.handle),"drain queue start")
        self.queue_epoch = time.monotonic()

    @staticmethod
    def _check(ret, action):
        if ret < 0: raise OSError(-ret,f"ALSA {action}: {errno.errorcode.get(-ret,ret)}")
        return ret

    def discover(self):
        with self.scan_lock:
            return self._discover()

    def _discover(self):
        ci, pi = ClientInfoP(), PortInfoP()
        self._check(self.ci_malloc(byref(ci)),"allocate client info")
        try:
            self._check(self.pi_malloc(byref(pi)),"allocate port info")
            try:
                found = {}
                self.ci_set(ci,-1)
                while self.ci_next(self.handle,ci) >= 0:
                    cid = self.ci_id(ci)
                    if cid in (0,14,self.client_id) or self.ci_type(ci) != 2: continue  # hardware/kernel clients only
                    raw = self.ci_name(ci); cname = raw.decode("utf-8","replace") if raw else f"Client {cid}"
                    self.pi_set_client(pi,cid); self.pi_set_port(pi,-1)
                    while self.pi_next(self.handle,pi) >= 0:
                        caps = self.pi_caps(pi)
                        if caps & (PORT_WRITE|SUBS_WRITE) != (PORT_WRITE|SUBS_WRITE): continue
                        pid = self.pi_id(pi); rawp = self.pi_name(pi)
                        pname = rawp.decode("utf-8","replace") if rawp else f"Port {pid}"
                        found[(cid,pid)] = f"{cname} / {pname} ({cid}:{pid})"
                chosen = dict(list(sorted(found.items()))[:self.max_outputs])
                with self.lock:
                    for key in list(self.outputs):
                        if key not in chosen:
                            try: self.disconnect_to(self.handle,self.port_id,*key)
                            except Exception: pass
                            self.outputs.pop(key,None)
                    for key,name in chosen.items():
                        if key not in self.outputs:
                            ret = self.connect_to(self.handle,self.port_id,*key)
                            if ret >= 0 or ret == -errno.EBUSY: self.outputs[key] = name
                    return list(self.outputs.values())
            finally: self.pi_free(pi)
        finally: self.ci_free(ci)

    def _event(self, kind, direct=True, tag=0):
        ev=Event(); ev.type=kind; ev.source.client=self.client_id; ev.source.port=self.port_id
        ev.dest.client=ADDR_SUBSCRIBERS; ev.dest.port=0
        ev.queue=QUEUE_DIRECT if direct else self.queue_id; ev.tag=tag&255
        return ev

    def send_transport(self, kind):
        with self.lock:
            ev=self._event(kind)
            self._check(self.output_direct(self.handle,byref(ev)),"send transport")
            self._check(self.drain(self.handle),"drain transport")

    def send_transport_to(self, name, kind):
        """Prime a newly connected hardware output without restarting others."""
        with self.lock:
            key = next((k for k, value in self.outputs.items() if value == name), None)
            if key is None: return
            ev = self._event(kind)
            ev.dest.client, ev.dest.port = key
            self._check(self.output_direct(self.handle,byref(ev)),"send device transport")
            self._check(self.drain(self.handle),"drain device transport")

    def schedule_clock(self, target):
        delta=max(0.0,target-self.queue_epoch); sec=int(delta)
        ev=self._event(EVENT_CLOCK,False,CLOCK_TAG); ev.flags=TIME_STAMP_REAL
        rt=RealTime.from_address(ctypes.addressof(ev)+Event.time.offset)
        rt.tv_sec=sec; rt.tv_nsec=int((delta-sec)*1_000_000_000)
        with self.lock:
            self._check(self.output(self.handle,byref(ev)),"schedule clock")
            self._check(self.drain(self.handle),"drain clock")

    def cancel_clock(self):
        with self.lock:
            rm=RemoveEventsP()
            if self.rm_malloc(byref(rm)) < 0: return
            try:
                self.rm_cond(rm,REMOVE_OUTPUT|REMOVE_TAG_MATCH)
                self.rm_tag(rm,CLOCK_TAG); self.rm_queue(rm,self.queue_id)
                self.rm_events(self.handle,rm); self.drain(self.handle)
            finally: self.rm_free(rm)

    def send_panic(self):
        with self.lock:
            for ch in range(16):
                for cc in (120,121,123):
                    ev=self._event(EVENT_CONTROLLER)
                    ev.data.control.channel=ch; ev.data.control.param=cc; ev.data.control.value=0
                    self._check(self.output_direct(self.handle,byref(ev)),"send panic")
            self._check(self.drain(self.handle),"drain panic")

    def close(self):
        with self.lock:
            if self.closed: return
            self.closed=True
            try: self.cancel_clock()
            except Exception: pass
            for key in list(self.outputs):
                try: self.disconnect_to(self.handle,self.port_id,*key)
                except Exception: pass
            self.outputs.clear()
            if self.queue_id >= 0:
                try: self.control_queue(self.handle,self.queue_id,EVENT_STOP,0,None)
                except Exception: pass
                try: self.free_queue(self.handle,self.queue_id)
                except Exception: pass
            if self.handle:
                self.close_fn(self.handle); self.handle=SeqP()
