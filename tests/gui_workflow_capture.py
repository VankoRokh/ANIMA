"""Optional X11 framebuffer PNG capture of actual mapped widgets; stdlib only."""
import ctypes as c
import ctypes.util
from pathlib import Path
import struct
import zlib


class XImage(c.Structure):
    _fields_=[(n,c.c_int) for n in ('width','height','xoffset','format')]+[('data',c.c_void_p)]+[(n,c.c_int) for n in
        ('byte_order','bitmap_unit','bitmap_bit_order','bitmap_pad','depth','bytes_per_line','bits_per_pixel')]+[(n,c.c_ulong) for n in ('red_mask','green_mask','blue_mask')]


def capture(widget, path):
    """Real visible X11 window pixels. No conceptual rendering or image editing."""
    widget.update_idletasks()
    if not widget.winfo_exists() or not widget.winfo_viewable():raise RuntimeError('Capture target not mapped; no image claimed')
    name=c.util.find_library('X11')
    if not name:raise RuntimeError('X11 capture unavailable; screenshots BLOCKED')
    lib=c.CDLL(name);lib.XOpenDisplay.argtypes=[c.c_char_p];lib.XOpenDisplay.restype=c.c_void_p
    lib.XGetImage.argtypes=[c.c_void_p,c.c_ulong,c.c_int,c.c_int,c.c_uint,c.c_uint,c.c_ulong,c.c_int];lib.XGetImage.restype=c.POINTER(XImage)
    lib.XDestroyImage.argtypes=[c.POINTER(XImage)];lib.XCloseDisplay.argtypes=[c.c_void_p]
    display=lib.XOpenDisplay(None)
    if not display:raise RuntimeError('Desktop display unavailable; screenshots BLOCKED')
    image=None;errors=[]
    # External-display X errors must not reach Tk's handler for its own display.
    handler_type=c.CFUNCTYPE(c.c_int,c.c_void_p,c.c_void_p)
    handler=handler_type(lambda display,event:(errors.append(True),0)[1])
    lib.XSetErrorHandler.argtypes=[c.c_void_p];lib.XSetErrorHandler.restype=c.c_void_p
    previous=lib.XSetErrorHandler(c.cast(handler,c.c_void_p))
    try:
        width,height=widget.winfo_width(),widget.winfo_height()
        image=lib.XGetImage(display,widget.winfo_id(),0,0,width,height,c.c_ulong(-1).value,2)
        if not image or errors:raise RuntimeError('X11 framebuffer not ready; no image claimed')
        view=image.contents
        if (view.bits_per_pixel,view.byte_order,view.red_mask,view.green_mask,view.blue_mask)!=(32,0,0xff0000,0xff00,0xff):raise RuntimeError('Unsupported X11 pixel format')
        data=c.string_at(view.data,view.bytes_per_line*height);rows=[]
        for y in range(height):
            row=data[y*view.bytes_per_line:y*view.bytes_per_line+width*4];rgb=bytearray(width*3)
            rgb[0::3]=row[2::4];rgb[1::3]=row[1::4];rgb[2::3]=row[0::4];rows.append(b'\0'+rgb)
        def chunk(kind,payload):return struct.pack('!I',len(payload))+kind+payload+struct.pack('!I',zlib.crc32(kind+payload)&0xffffffff)
        payload=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',width,height,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows),6))+chunk(b'IEND',b'')
        with Path(path).open('xb') as stream:stream.write(payload)
        return dict(path=str(path),width=width,height=height,source='Actual X11 window framebuffer; not a mockup')
    finally:
        if image:lib.XDestroyImage(image)
        lib.XCloseDisplay(display)
        lib.XSetErrorHandler(previous)


def wait_for(root, app, predicate, seconds=8):
    """Observe with Tk's actual event loop; same finite wall deadline per phase."""
    import time
    from tkinter import TclError
    started=time.monotonic();expired=[False];timer=[None]
    def tick():
        if app.closed:return
        if time.monotonic()-started>=seconds:expired[0]=True;root.quit();return
        if predicate():root.quit();return
        timer[0]=root.after(20,tick)
    timer[0]=root.after(0,tick)
    root.mainloop()
    if timer[0] is not None and not app.closed:
        try:root.after_cancel(timer[0])
        except TclError:pass
    print('workflow observation',round(time.monotonic()-started,3),'s',flush=True)
    assert not app.closed and not expired[0] and predicate(),app.details
