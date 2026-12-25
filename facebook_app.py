"""Local-only SOCMan Facebook Page text publishing gateway. Never expose publicly as-is."""
import os,json,urllib.request,urllib.parse,urllib.error
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
ROOT=Path(__file__).parent
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT/'site'),**kwargs)
 def respond(self,status,payload):
  raw=json.dumps(payload).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
 def do_GET(self):
  if self.path=='/api/facebook/status':return self.respond(200,{'configured':bool(os.environ.get('FB_PAGE_ID') and os.environ.get('FB_PAGE_TOKEN'))})
  return super().do_GET()
 def do_POST(self):
  if self.path!='/api/facebook/post':return self.respond(404,{'error':'Not found'})
  page=os.environ.get('FB_PAGE_ID','');token=os.environ.get('FB_PAGE_TOKEN','')
  if not page or not token:return self.respond(503,{'error':'Set FB_PAGE_ID and FB_PAGE_TOKEN in your terminal first. No post was sent.'})
  if not page.isdigit():return self.respond(400,{'error':'Invalid Facebook Page ID.'})
  try:
   size=int(self.headers.get('Content-Length','0'))
   if size<1 or size>5000:return self.respond(400,{'error':'Invalid request length'})
   payload=json.loads(self.rfile.read(size));message=str(payload.get('message','')).strip()
   if not 1<=len(message)<=2000:return self.respond(400,{'error':'Post must contain 1-2000 characters.'})
   body=urllib.parse.urlencode({'message':message}).encode()
   req=urllib.request.Request('https://graph.facebook.com/v27.0/'+page+'/feed',data=body,headers={'Authorization':'Bearer '+token,'Content-Type':'application/x-www-form-urlencoded'},method='POST')
   try:
    with urllib.request.urlopen(req,timeout=25) as res:data=json.load(res)
   except urllib.error.HTTPError as e:
    details=json.loads(e.read().decode());return self.respond(e.code,{'error':details.get('error',{}).get('message','Facebook API rejected request.')})
   return self.respond(200,{'id':data.get('id','unknown')})
  except Exception as e:
   print('Facebook API error:',type(e).__name__);return self.respond(502,{'error':'Facebook request failed. Check Page permissions and server logs.'})
if __name__=='__main__':
 print('SOCMan Facebook: http://127.0.0.1:8000');ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
