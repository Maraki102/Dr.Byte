import sys,json,io
sys.path.insert(0,'.')
import cards_lang as c
from PIL import Image
L=sys.argv[1] if len(sys.argv)>1 else 'it'
c.LABELS[L+'p']=c.LABELS[L][:1]+("Clement's Bartender's Bible",)+c.LABELS[L][2:]
ids=[r['id'] for r in json.load(open('/home/user/academy/data/recipes.json'))]
pages=[]
for i in ids:
    im=c.render_card(i,L+'p').resize((720,1194),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'JPEG',quality=82); b.seek(0); pages.append(Image.open(b).convert('RGB'))
pages[0].save(f'/home/user/Dr.Byte/academy-ad/Clements-Bartenders-Bible-{L}.pdf',save_all=True,append_images=pages[1:],resolution=100)
