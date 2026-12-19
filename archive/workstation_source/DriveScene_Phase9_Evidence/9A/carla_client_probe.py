import carla,sys,time
print('module',carla.__file__,'python',sys.version,flush=True)
for h in ('127.0.0.1','localhost'):
    try:
        c=carla.Client(h,2000,1);print('client version',c.get_client_version(),h,flush=True);c.set_timeout(8)
        print('server version',c.get_server_version(),h,flush=True)
        print('world map',c.get_world().get_map().name,flush=True)
        break
    except Exception as e:print('FAIL',h,repr(e),flush=True)
