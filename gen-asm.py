#!/usr/bin/env python
import array
import functools
import re
import tempfile
import os
import subprocess
import sys

stack_size = 256
nstacks = 3 # technically 2 but the device page is close enough to a stack
nevent_bytes = 8
reset_vector = 0x100
map_w = 500
map_h = 500
storage_tiles_y_start = 15

def cmds(bytecode_input):
	tiles_per_byte = 2
	start = storage_tiles_y_start * map_w + (stack_size*nstacks + reset_vector) * tiles_per_byte
	x = start%map_w
	y = start//map_w
	for bs in iter(functools.partial(bytecode_input.read, 1), b''):
		opcode = bs[0]
		yield f"<EventCommand><code>3015</code><indent>0</indent><string></string><parameters>0 0 0 {opcode&127} {x} {y} 1 1 0</parameters></EventCommand>"
		x += 1
		if x >= map_w:
			x = 0
			y += 1
		if y >= map_h:
			raise Exception("input too big")
		yield f"<EventCommand><code>3015</code><indent>0</indent><string></string><parameters>0 0 0 {opcode>>7} {x} {y} 1 1 0</parameters></EventCommand>"
		x += 1
		if x >= map_w:
			x = 0
			y += 1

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
