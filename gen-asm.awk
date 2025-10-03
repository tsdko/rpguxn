#!/usr/bin/awk -f

/<Event id="0005"/ { in_event = 1 }
in_event > 0 && /<event_commands>/ { in_commands = 1; print }
!in_commands { print }
in_commands {
	if(!commands_done) {
		system("python ../gen-asm.py ../init.tal")
		commands_done = 1
		in_event = -1
	}
	if(/<\/event_commands>/) {
		print
		in_commands = 0
	}
}
