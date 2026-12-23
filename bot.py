import os,json,io
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
from telegram import Update,InlineKeyboardButton,InlineKeyboardMarkup
from telegram.ext import Application,CommandHandler,MessageHandler,CallbackQueryHandler,ContextTypes,filters

TOKEN=os.getenv("BOT_TOKEN")
ADMINS={int(x) for x in os.getenv("ADMIN_IDS","").split(",") if x.strip()}
FILE="questions.json"

def tests():
    with open(FILE,encoding="utf-8") as f:return json.load(f)
def ft(n,b=False):
    paths=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","C:/Windows/Fonts/arialbd.ttf" if b else "C:/Windows/Fonts/arial.ttf"]
    for x in paths:
        if os.path.exists(x):return ImageFont.truetype(x,n)
    return ImageFont.load_default()
def level(p):
    return ("SUPER BILIMDON" if p>=90 else "A'LOCHI O'QUVCHI" if p>=80 else "BILIMDON O'QUVCHI" if p>=70 else "TIRISHQOQ O'QUVCHI" if p>=60 else "ISHTIROKCHI")
def cert(name,title,score,total,pct,lv):
    colors={"SUPER BILIMDON":("#fff0c2","#996000"),"A'LOCHI O'QUVCHI":("#e5efff","#2457a6"),"BILIMDON O'QUVCHI":("#e1f5e9","#18794e"),"TIRISHQOQ O'QUVCHI":("#ffeadf","#a64b22"),"ISHTIROKCHI":("#f0e5fa","#7042a0")}
    bg,c=colors[lv]; im=Image.new("RGB",(1500,1000),bg);d=ImageDraw.Draw(im)
    d.rounded_rectangle((35,35,1465,965),radius=40,outline=c,width=16)
    d.rounded_rectangle((65,65,1435,935),radius=30,outline=c,width=4)
    def t(y,s,n=38,b=False,col="#222"):d.text((750,y),s,font=ft(n,b),fill=col,anchor="mm")
    t(150,"TOPQIR BOLAJON",42,True,c);t(280,"SERTIFIKAT",90,True,c);t(390,"Ushbu sertifikat taqdim etiladi:",32)
    t(490,name[:40],55,True);t(600,lv,46,True,c);t(690,f"Test: {title[:50]}",28)
    t(755,f"Natija: {score}/{total}  |  {pct}%",34,True);t(845,"O'qituvchi: SURAYYO MURODOVA",30,True,c)
    t(900,datetime.now().strftime("%d.%m.%Y"),23)
    out=io.BytesIO();im.save(out,"PNG");out.seek(0);return out

async def start(u,c):
    c.user_data.clear();c.user_data["stage"]="name"
    await u.message.reply_text("Assalomu alaykum! 👋\\nTOPQIR BOLAJON test botiga xush kelibsiz.\\nSertifikat uchun ism-familiyangizni kiriting:")
async def text(u,c):
    s=c.user_data.get("stage");v=u.message.text.strip()
    if s=="name":
        if len(v)<3: await u.message.reply_text("Ism-familiyani to'liq kiriting.");return
        c.user_data["name"]=v
        kb=[[InlineKeyboardButton(x["title"],callback_data=f"test:{i}")] for i,x in enumerate(tests())]
        await u.message.reply_text("Testni tanlang:",reply_markup=InlineKeyboardMarkup(kb))
    elif s=="add":
        try:
            obj=json.loads(v);a=tests();a.append(obj)
            with open(FILE,"w",encoding="utf-8") as f:json.dump(a,f,ensure_ascii=False,indent=2)
            c.user_data["stage"]=None;await u.message.reply_text("✅ Test qo'shildi.")
        except Exception as e:await u.message.reply_text(f"JSON xatosi: {e}")
async def choose(u,c):
    q=u.callback_query;await q.answer();i=int(q.data.split(":")[1]);c.user_data.update(test=i,pos=0,answers=[],stage="quiz")
    await q.edit_message_text("Test boshlandi! Savollarga javob bering.")
    await ask(q.message.chat_id,c)
async def ask(chat,c):
    test=tests()[c.user_data["test"]];i=c.user_data["pos"];item=test["questions"][i]
    kb=[[InlineKeyboardButton(f"{'ABCD'[j]}) {x}",callback_data=f"ans:{j}")] for j,x in enumerate(item["options"])]
    await c.bot.send_message(chat,f"❄️ {i+1}/{len(test['questions'])}\\n{item['question']}",reply_markup=InlineKeyboardMarkup(kb))
async def answer(u,c):
    q=u.callback_query;await q.answer()
    if c.user_data.get("stage")!="quiz":return
    c.user_data["answers"].append(int(q.data.split(":")[1]));c.user_data["pos"]+=1
    test=tests()[c.user_data["test"]]
    await q.edit_message_reply_markup(reply_markup=None)
    if c.user_data["pos"]<len(test["questions"]):await ask(q.message.chat_id,c);return
    score=sum(a==x["answer"] for a,x in zip(c.user_data["answers"],test["questions"]));total=len(test["questions"]);pct=round(score*100/total);lv=level(pct)
    c.user_data["stage"]="done"
    await c.bot.send_message(q.message.chat_id,f"🎉 {c.user_data['name']}!\\nTo'g'ri javob: {score}/{total}\\nNatija: {pct}%\\nSertifikat: {lv}")
    await c.bot.send_photo(q.message.chat_id,cert(c.user_data["name"],test["title"],score,total,pct,lv),caption="🏅 Sertifikatingiz tayyor! Yangi test uchun /start bosing.")
async def add(u,c):
    if u.effective_user.id not in ADMINS:await u.message.reply_text("Bu buyruq faqat o'qituvchi uchun.");return
    c.user_data["stage"]="add"
    await u.message.reply_text('Yangi testni JSON yuboring. Namuna: {"title":"Namuna","questions":[{"question":"2+2=?","options":["3","4","5","6"],"answer":1}]}')
async def cancel(u,c):
    c.user_data["stage"]=None;await u.message.reply_text("Bekor qilindi. /start bosing.")
def main():
    if not TOKEN:raise RuntimeError("BOT_TOKEN sozlanmagan.")
    app=Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start",start));app.add_handler(CommandHandler("addtest",add));app.add_handler(CommandHandler("cancel",cancel))
    app.add_handler(CallbackQueryHandler(choose,pattern=r"^test:"));app.add_handler(CallbackQueryHandler(answer,pattern=r"^ans:"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,text));app.run_polling()
if __name__=="__main__":main()
