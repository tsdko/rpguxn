#!/usr/bin/awk -f
# input: lcf2xml'd map file
# this does not actually parse the xml, cursed, will probably break
# if there's somehow a string with the stuff we match inside one of the command string args or something

BEGIN {
	# 64k ram + 256 working stack + 256 return stack + 256 device page
	#mem_size = 64*1024 + 256 + 256 + 256
	# reduced to 4k ram for early development
	mem_size = 4096 + 256 + 256 + 256
	# each event can store up to 8 bytes of data
	ev_count = mem_size / 8
}

/<Event id="0010">/{rec_event=1}
rec_event {
	ev_template = ev_template $0 "\n"
	if(/<\/Event>/) {
		sub(/\n$/, "", ev_template)
		rec_event = -1
		for(i = 0; i < ev_count; i++) {
			ev = ev_template
			sub(/id="0010"/, sprintf("id=\"%04d\"", 10 + i), ev)
			print ev
		}
	}
}
rec_event <= 0 {
	# all events past the storage template event are supposed to be used
	# for storage so it should be safe to get rid of the existing ones
	if(/<Event id=/ && ev_template)
		ignore_event = 1

	# !rec_event: dumb special case for the last line of the storage template event
	if(!ignore_event && !rec_event)
		print

	if(/<\/Event>/) {
		# dumb special case for the last line of the storage template event
		rec_event = 0
		if(ignore_event)
			ignore_event = 0
	}
}
