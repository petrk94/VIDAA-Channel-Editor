import os, shutil, subprocess, sys, tempfile, unittest, urllib.request, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

class LauncherTests(unittest.TestCase):
    def command(self, root):
        if os.name == 'nt':
            return ['cmd.exe','/d','/c','Start-Windows.bat','--help']
        return ['sh',str(root/'Start-Linux.sh'),'--help']
    def test_existing_python_offline(self):
        env = dict(os.environ, VIDAA_OFFLINE='1', VIDAA_FORCE_PORTABLE='0')
        # Ensure the test interpreter is available to the platform launcher.
        env['PATH'] = str(Path(sys.executable).parent)+os.pathsep+env['PATH']
        result = subprocess.run(self.command(ROOT), cwd=ROOT, env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        self.assertIn('--no-browser',result.stdout)
    def test_no_runtime_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'editor with spaces'; root.mkdir()
            for f in ['Start-Linux.sh','Start-Windows.bat','app.py']:
                shutil.copy2(ROOT/f,root/f)
            shutil.copytree(ROOT/'launchers',root/'launchers')
            env=dict(os.environ,VIDAA_OFFLINE='1',VIDAA_FORCE_PORTABLE='1')
            result=subprocess.run(self.command(root),cwd=root,env=env,input='\n',capture_output=True,text=True,timeout=30)
            self.assertNotEqual(result.returncode,0)
            self.assertIn('Offline mode',result.stdout+result.stderr)
            self.assertFalse((root/'.runtime'/'uv').exists())
            self.assertFalse((root/'.runtime'/'uv.exe').exists())
    def test_local_start_and_quit(self):
        process=subprocess.Popen([sys.executable,str(ROOT/'app.py'),'--no-browser'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            first=process.stdout.readline(); url=process.stdout.readline().strip()
            self.assertIn('VIDAA Channel Editor',first); self.assertTrue(url.startswith('http://127.0.0.1:'),url)
            with urllib.request.urlopen(url,timeout=5) as response: html=response.read().decode()
            token=re.search(r'name="editor-token" content="([a-f0-9]+)"',html).group(1)
            request=urllib.request.Request(url+'api/quit',data=b'{}',headers={'X-Editor-Token':token,'Content-Type':'application/json'})
            with urllib.request.urlopen(request,timeout=5) as response: self.assertEqual(json.load(response),{'ok':True})
            self.assertEqual(process.wait(timeout=5),0)
        finally:
            if process.poll() is None: process.kill()
            process.communicate(timeout=5)
