"""CARLA-to-DriveScene calibrated coordinate adapter (no actor truth in inference)."""
import math
import numpy as np
# CARLA: left-handed +x forward, +y right, +z up.
# DS/nuScenes ego and global: right-handed +x forward, +y left, +z up.
# Optical: right-handed +x right, +y down, +z forward.
REFLECT=np.diag([1.,-1.,1.,1.])
OPTICAL_FROM_CARLA_SENSOR=np.array([[0.,1.,0.,0.],[0.,0.,-1.,0.],[1.,0.,0.,0.],[0.,0.,0.,1.]])
def as_transform(m):
    a=np.asarray(m,dtype=np.float64)
    if a.shape!=(4,4) or not np.isfinite(a).all() or not np.allclose(a[3],[0,0,0,1],atol=1e-7):raise ValueError("invalid homogeneous transform")
    if not np.allclose(a[:3,:3].T@a[:3,:3],np.eye(3),atol=2e-6):raise ValueError("rotation not orthonormal")
    return a
def calibration_matrix(width,height,hfov_deg):
    if width<1 or height<1 or not 0<hfov_deg<180:raise ValueError("invalid camera")
    f=width/(2.*math.tan(math.radians(hfov_deg)/2))
    return np.array([[f,0,width/2.],[0,f,height/2.],[0,0,1.]])
def ds_world_from_ego(carla_world_from_ego):
    return REFLECT@as_transform(carla_world_from_ego)@REFLECT
def ds_world_from_optical(carla_world_from_cam):
    return REFLECT@as_transform(carla_world_from_cam)@OPTICAL_FROM_CARLA_SENSOR.T
def ds_ego_from_optical(carla_world_from_ego,carla_world_from_cam):
    return np.linalg.inv(ds_world_from_ego(carla_world_from_ego))@ds_world_from_optical(carla_world_from_cam)
def apply(m,points):
    a=np.asarray(points,dtype=np.float64)
    return a@m[:3,:3].T+m[:3,3]
def ds_world_points(carla_world_points):
    return np.asarray(carla_world_points,dtype=np.float64)*np.array([1.,-1.,1.])
def project(optical_points,K):
    p=np.asarray(optical_points,dtype=np.float64)
    valid=p[:,2]>1e-6
    uv=np.full((len(p),2),np.nan)
    h=p[valid]@np.asarray(K,dtype=np.float64).T
    uv[valid]=h[:,:2]/h[:,2,None]
    return uv,valid
def backproject(uv,optical_z,K):
    a=np.asarray(uv,dtype=np.float64)
    z=np.asarray(optical_z,dtype=np.float64)
    if np.any(z<=0):raise ValueError("optical depth must be positive")
    return (np.c_[a,np.ones(len(a))]@np.linalg.inv(K).T)*z[:,None]
