#!/usr/bin/env python
import array
import functools
import tempfile
import os
import subprocess
import sys

stack_size = 256
nstacks = 3 # technically 2 but the device page is close enough to a stack
nevent_bytes = 8
reset_vector = 0x100
storage_event_id_start = 10

def cmds(bytecode_input):
	event_id = storage_event_id_start + (stack_size * nstacks + reset_vector)//nevent_bytes
	buf = array.array('B', [0]*8)
	for _ in iter(functools.partial(bytecode_input.readinto, buf), 0):
		x = int.from_bytes(buf[:4], "big", signed=True)
		y = int.from_bytes(buf[4:], "big", signed=True)
		yield f"<EventCommand><code>10860</code><indent>0</indent><string></string><parameters>{event_id} 0 {x} {y}</parameters></EventCommand>"
		event_id += 1
		for i in range(len(buf)):
			buf[i] = 0
	# erase event (we expect the setup event to be autorun, erase to avoid inf looping)
	yield "<EventCommand><code>12320</code><indent>0</indent><string></string><parameters></parameters></EventCommand>"
	# v[20] = 0x100 (set PC to the reset vector)
	yield "<EventCommand><code>10220</code><indent>0</indent><string></string><parameters>0 20 0 0 0 256 0</parameters></EventCommand>"


if __name__ == "__main__":
	fd, path = tempfile.mkstemp()
	try:
		cp = subprocess.run(["uxnasm", sys.argv[1], path], capture_output=True)
		if cp.stdout:
			sys.stderr.buffer.write(cp.stdout)
		if cp.stderr:
			sys.stderr.buffer.write(cp.stderr)
		with os.fdopen(fd, "rb") as f:
			for cmd in cmds(f):
				print(cmd)
	finally:
		os.remove(path)
		try:
			os.remove(path + ".sym")
		except FileNotFoundError:
			pass
