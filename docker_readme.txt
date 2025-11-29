
http://localhost:5001/docs#/default/health_health_get

curl -X POST "http://localhost:5001/api/classify" ^
     -H "Content-Type: application/json" ^
     -d "{\"image_path\": \"images/test.jpg\", \"confidence_threshold\": 0.3}"


docker hub
c:\>docker images

fastapi_docker-inference-service
docker tag fastapi_docker-inference-service ravantech159/cone-inspector:v1

PS C:\Users\User\Downloads\Fastapi_Docker> docker images
REPOSITORY                                       TAG                            IMAGE ID       CREATED         SIZE
fastapi_docker-inference-service                 latest                         0f2d6a50ac1c   4 hours ago     12.6GB
postgres                                         16                             fec2740c5178   5 months ago    617MB
code-interpreter                                 latest                         22a6471e1be2   7 months ago    96.8MB
python                                           3.12-alpine                    c08bfdbffc91   7 months ago    73.2MB
postgres                                         15                             b3a3b666dfb3   9 months ago    677MB
hello-world                                      latest                         e0b569a5163a   10 months ago   20.4kB
redis                                            7               
               93a8d83b707d   10 months ago   173MB
milvusdb/milvus                                  v2.4.17         
               27de2175c84d   12 months ago   2.24GB
apachesuperset.docker.scarf.sh/apache/superset   latest-dev                     3d384f95f1f6   12 months ago   4.27GB
minio/minio                                      RELEASE.2023-03-20T20-16-18Z   6d770d7f255c   2 years ago     365MB
quay.io/coreos/etcd                              v3.5.5          
               89b6debd4350   3 years ago     273MB
PS C:\Users\User\Downloads\Fastapi_Docker> docker tag fastapi_docker-inference-service ravantech159/cone-inspector:v1
PS C:\Users\User\Downloads\Fastapi_Docker> docker login
Authenticating with existing credentials...
Login Succeeded

PS C:\Users\User\Downloads\Fastapi_Docker> docker push ravantech159/cone-inspector:v1
The push refers to repository [docker.io/ravantech159/cone-inspector]
4f4fb700ef54: Mounted from library/redis 
f86ba98c4d0f: Pushed 
15735042b800: Pushed 
f86ba98c4d0f: Pushed
15735042b800: Pushed
0763aa8908cb: Pushed
3f28d88050d3: Pushed
2fd0c7da75bf: Pushed
9793cbb1e51a: Pushed
683c3659b1e9: Pushed
ca487095b2ea: Pushed
cdc93a8c9590: Pushed
v1: digest: sha256:0f2d6a50ac1cf2b42d0cdec3672dfd97a247fc3fb612ce0f41439e669899e029 size: 856
PS C:\Users\User\Downloads\Fastapi_Docker>
