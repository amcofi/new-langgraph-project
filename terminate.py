import psutil

def terminate_langgraph(port=5678):
	"""
	Terminates the process listening on the specified port and all its ancestors up to (and including) LangGraph.
	"""

	# Normalize ancestor_name for cross-platform compatibility
	ancestor_names = ["langgraph.exe", "langgraph"]

	for conn in psutil.net_connections(kind='inet'):
		if conn.laddr.port == port and conn.status == psutil.CONN_LISTEN:
			pid = conn.pid
			if pid:
				try:
					proc = psutil.Process(pid)
					# Collect ancestors up to ancestor_name (case-insensitive, cross-platform)
					ancestry = [proc]
					for ancestor in proc.parents():
						ancestry.append(ancestor)
						anc_name = ancestor.name().lower()
						if anc_name in ancestor_names:
							break
					# Terminate all processes in ancestry
					for p in ancestry:
						try:
							print(f"Terminating PID {p.pid}, name: {p.name()}")
							p.terminate()
						except Exception as e:
							print(f"Failed to terminate PID {p.pid}: {e}")
					psutil.wait_procs(ancestry, timeout=5)
					print(f"Terminated process tree up to LangGraph")
					return True
				except Exception as e:
					print(f"Failed to terminate ancestry: {e}")
					return False
	print(f"No process found listening on port {port}")
	return False


if __name__ == "__main__":
	import sys
	if len(sys.argv) > 1:
		try:
			port = int(sys.argv[1])
		except ValueError:
			print(f"Invalid port: {sys.argv[1]}. Using default port 5678.")
			port = 5678
	else:
		port = 5678
	terminate_langgraph(port)

