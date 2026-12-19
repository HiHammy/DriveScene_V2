import socket,time
for host in ('127.0.0.1','localhost'):
    try:
        t=time.monotonic()
        with socket.create_connection((host,2000),timeout=3) as s:
            print('connected',host,s.getsockname(),s.getpeername(),time.monotonic()-t,flush=True)
            s.settimeout(8)
            s.sendall(bytes.fromhex('940001a776657273696f6e9191c2'))
            r=s.recv(4096)
            print('RPC reply',r.hex(),repr(r),flush=True)
    except Exception as e:print(host,repr(e),flush=True)

