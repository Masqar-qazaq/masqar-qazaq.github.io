# показать сетки из программ с numba: отдельный процесс, потому что у Blender своя numpy
import pickle,subprocess
def show(parts,path,**k):
    pickle.dump(dict(parts=parts,path=path,k=k),open('/tmp/_see.pkl','wb'));r=subprocess.run(['python3','/home/claude/adam/see.py','/tmp/_see.pkl'],capture_output=True,text=True)
    if r.returncode:print(r.stderr[-1500:])
