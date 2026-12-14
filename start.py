"""Start the local services and browser UI with one command."""
import os, shutil, socket, subprocess, sys, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parent
if not shutil.which('node'):
 print('Node.js 22.6+ is required for the TypeScript Inbox Agent.'); raise SystemExit(1)
if sys.version_info < (3,10): print('Python 3.10+ is required.'); raise SystemExit(1)
procs=[]
ports=(8000,8001,8002,8003)
busy=[]
for port in ports:
 sock=socket.socket()
 try:sock.bind(('127.0.0.1',port))
 except OSError:busy.append(port)
 finally:sock.close()
if busy:
 print('Cannot start: these project ports are already in use: '+', '.join(map(str,busy)))
 print('Stop the previous project run with Ctrl+C in its terminal, then run python .\\start.py again.')
 raise SystemExit(1)
class UI(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT/'web'),**kw)
 def log_message(self,*a):pass
def launch(label,cmd):
 p=subprocess.Popen(cmd,cwd=ROOT); procs.append((label,p)); print(f'{label} started (pid {p.pid})')
launch('Knowledge Brain',[sys.executable,str(ROOT/'task1-knowledge-brain'/'main.py')]); time.sleep(.4)
launch('Inbox Agent',['node','--experimental-strip-types',str(ROOT/'task2-inbox-agent'/'src'/'server.ts')])
launch('Meeting-to-Scope',[sys.executable,str(ROOT/'task3-meeting-to-scope'/'main.py')])
time.sleep(.5)
failed=[(label,p) for label,p in procs if p.poll() is not None]
if failed:
 for _,p in procs:
  if p.poll() is None:p.terminate()
 print('A service failed to start: '+', '.join(label for label,_ in failed))
 raise SystemExit(1)
srv=ThreadingHTTPServer(('127.0.0.1',8000),UI); print('\nOpen http://127.0.0.1:8000\nPress Ctrl+C to stop all services.')
try:srv.serve_forever()
except KeyboardInterrupt:pass
finally:
 srv.server_close()
 for _,p in procs:
  if p.poll() is None:p.terminate()
 for _,p in procs:
  try:p.wait(timeout=3)
  except subprocess.TimeoutExpired:p.kill()
