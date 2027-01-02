"""Render original, narrated English micro-lessons with no paid API or borrowed media.

This is a finite, reviewed starter catalogue. It never repeats an exhausted batch.
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont

# Each lesson has an explanatory hook, example, short practice and a takeaway.
# Original material authored for this project, for adult/general audiences.
LESSONS = [
 ("ask-price", "Ask the price naturally", "Shopping", "How much is this?", "You see a jacket you like. Ask, how much is this?", "It's twenty dollars.", "The shop assistant answers, it's twenty dollars.", "Try it: ask about a coffee.", "Now ask, how much is this coffee?", "How much is + item?", "Use how much is, then name the item."),
 ("polite-request", "A softer way to ask for help", "Everyday", "Could you help me?", "Instead of a command, try, could you help me?", "Could you show me?", "When you are lost, ask, could you show me the way?", "Try it: ask for a bag.", "Say, could you give me a bag, please?", "Could you + verb?", "Start with could you, then use the base verb."),
 ("hotel-reservation", "Check in at a hotel", "Travel", "I have a reservation.", "At the hotel desk, say, I have a reservation.", "It's under my name.", "Give the receptionist your name after that sentence.", "Try it: ask about breakfast.", "Say, what time is breakfast?", "One clear sentence at a time.", "Keep your questions short and clear."),
 ("on-my-way", "Tell someone you're coming", "Everyday", "I'm on my way.", "If you have already started travelling, say, I'm on my way.", "I'll be there soon.", "Add, I'll be there soon, if you expect to arrive shortly.", "Try it: reply to Where are you?", "Answer, I'm on my way.", "On my way = coming now.", "Use this when you are actually travelling."),
 ("pay-by-card", "Pay by card in English", "Shopping", "Can I pay by card?", "At checkout, ask, can I pay by card?", "Do you take cash?", "If you have cash instead, ask, do you take cash?", "Try it: ask for a receipt.", "Say, could I have a receipt, please?", "Can I pay by card?", "One question can make checkout much easier."),
 ("take-a-minute", "Buy a little thinking time", "Everyday", "Give me a minute.", "When you need a short moment, say, give me a minute.", "Just a second, please.", "A softer alternative is, just a second, please.", "Try it: answer the phone.", "Say, just a second, please.", "Pause without apologizing.", "Use these phrases when you need a brief pause."),
 ("take-a-taxi", "Give a taxi driver directions", "Travel", "Take me here, please.", "Show the address and say, take me here, please.", "Please stop here.", "Near your destination, say, please stop here.", "Try it: ask about time.", "Ask, how long will it take?", "Show the address if needed.", "You do not need a long sentence to give directions."),
 ("make-appointment", "Book an appointment", "Everyday", "I'd like to make an appointment.", "When you call to book a visit, start with, I'd like to make an appointment.", "Are you available tomorrow?", "Then ask, are you available tomorrow?", "Try it: accept a time.", "Say, that works for me.", "I'd like to + verb.", "This is a polite way to say what you want."),
 ("recommend", "Ask for a recommendation", "Shopping", "What do you recommend?", "At a cafe or restaurant, ask, what do you recommend?", "What's your most popular dish?", "If you cannot decide, ask about the most popular dish.", "Try it: choose your meal.", "Say, I'll have that, please.", "Ask, listen, then choose.", "Use these three short moves in a restaurant."),
 ("lost", "Ask for directions when lost", "Travel", "Where is the station?", "When you need directions, ask, where is the station?", "Is it far from here?", "Follow up with, is it far from here?", "Try it: check the direction.", "Ask, should I turn left?", "Repeat the key direction.", "Repeat the direction to make sure you understood."),
 ("cheaper", "Ask for a lower-priced option", "Shopping", "Do you have a cheaper one?", "If a product is above your budget, ask, do you have a cheaper one?", "That's a bit expensive.", "You can explain politely, that's a bit expensive.", "Try it: accept the other one.", "Say, I'll take this one.", "Cheaper = lower in price.", "Keep your tone friendly and neutral."),
 ("small-talk", "Reply to small talk", "Everyday", "How's it going?", "This is a casual greeting, not a request for a detailed report.", "Pretty good. How about you?", "Reply, pretty good. How about you?", "Try it: say things are okay.", "Say, not bad, thanks.", "Ask back naturally.", "A short reply plus a question keeps the conversation going."),
 ("airport", "Find your gate", "Travel", "Which gate is it?", "At the airport, ask which gate your flight leaves from.", "Is boarding open?", "Ask, is boarding open, to check if you can enter.", "Try it: ask about a delay.", "Say, is the flight delayed?", "Check the display too.", "Use the flight number when you need exact information."),
 ("supermarket", "Find something in a supermarket", "Shopping", "Where can I find the milk?", "Ask, where can I find the milk, when you cannot see it.", "It's in aisle three.", "You might hear, it's in aisle three.", "Try it: ask about bread.", "Say, where can I find the bread?", "Where can I find + item?", "Swap the item to ask about anything in the shop."),
 ("clarify", "Ask someone to repeat slowly", "Everyday", "Could you say that again?", "If you did not catch something, ask, could you say that again?", "A little more slowly, please.", "If they speak fast, add, a little more slowly, please.", "Try it: check a word.", "Ask, what does that mean?", "It's okay to ask again.", "A clear conversation is more important than speed."),
 ("order-coffee", "Order coffee confidently", "Shopping", "I'd like a small coffee.", "At the counter, say, I'd like a small coffee.", "To go, please.", "Use to go when you want to take it away.", "Try it: ask for milk.", "Say, could I have some milk?", "Size, drink, extras.", "Order with these three pieces of information."),
 ("check-out", "Check out of your hotel", "Travel", "I'd like to check out.", "At the front desk, say, I'd like to check out.", "Could I leave my bag here?", "If your flight is later, ask whether you can leave your bag.", "Try it: ask for a taxi.", "Say, could you call a taxi for me?", "Check out = leave the hotel.", "It means you are finishing your stay."),
 ("works-for-me", "Agree on a time", "Everyday", "Does three work for you?", "When planning to meet, ask if three o'clock is a good time.", "That works for me.", "If the time is fine, answer, that works for me.", "Try it: suggest four instead.", "Say, how about four?", "Work = be suitable.", "Here, work means a time or plan is suitable."),
]
START = dt.date(2027, 1, 2)
W, H = 1080, 1920

def load_catalogue():
    extra_path = Path(__file__).with_name("lessons_extra.json")
    extra = json.loads(extra_path.read_text(encoding="utf-8")) if extra_path.exists() else []
    if not isinstance(extra, list):
        raise ValueError("Additional catalogue must be a list")
    catalogue = list(LESSONS) + extra
    ids = set()
    import re
    for row in catalogue:
        if not isinstance(row, (list, tuple)) or len(row) != 11 or not all(isinstance(x, str) and x.strip() for x in row):
            raise ValueError("Each lesson requires 11 nonempty text fields")
        if not re.fullmatch(r"[a-z0-9-]{1,80}", row[0]) or row[0] in ids:
            raise ValueError("Unsafe or duplicate lesson ID")
        if any(len(x)>160 for x in row):
            raise ValueError("Lesson field is too long")
        ids.add(row[0])
    return catalogue

def daily_lessons(day, count=3, offset=0, catalogue=None):
    if not 1 <= count <= 3:
        raise ValueError("count must be 1 to 3")
    block = max(0, (day - START).days) * 3 + offset
    catalogue = load_catalogue() if catalogue is None else catalogue
    return catalogue[block:block+count]

def run(args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)

def probe(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))

def validate_video(path):
    result=probe(path)
    video=next((s for s in result["streams"] if s["codec_type"]=="video"),{})
    audio=next((s for s in result["streams"] if s["codec_type"]=="audio"),{})
    duration=float(result["format"]["duration"])
    if (video.get("width"), video.get("height"), video.get("codec_name"),audio.get("codec_name")) != (W,H,"h264","aac"):
        raise ValueError("Incorrect video format")
    if not 5<=duration<=60:
        raise ValueError(f"Duration outside range: {duration}")
    return {"width":W,"height":H,"duration_seconds":round(duration,2),"video_codec":"h264","audio_codec":"aac"}

def font(size, bold=False):
    path="/usr/share/fonts/truetype/dejavu/DejaVuSans"+("-Bold" if bold else "")+".ttf"
    return ImageFont.truetype(path,size)

def wrapped(draw, text, face, width):
    lines=[]
    current=""
    for word in text.split():
        test=(current+" "+word).strip()
        if current and draw.textlength(test,font=face)>width:
            lines.append(current)
            current=word
        else:
            current=test
    return "\n".join(lines+[current])

def card(path, title, phrase, speech, group, scene):
    colors=[("#102A43","#8FE3CF"),("#20334C","#F7BD73"),("#182F40","#A9CDFE"),("#263448","#D6EBA9")]
    bg, accent=colors[scene]
    im=Image.new("RGB",(W,H),bg)
    d=ImageDraw.Draw(im)
    d.ellipse((680,-300,1550,570),fill="#29455b")
    d.ellipse((-480,1300,460,2240),fill="#29455b")
    d.text((92,185),"EVERYDAY ENGLISH",font=font(36,True),fill=accent)
    d.text((92,254),group.upper(),font=font(32),fill="#C2D2DD")
    d.line((92,335,988,335),fill="#66849A",width=3)
    d.text((92,420),["LISTEN","EXAMPLE","YOUR TURN","REMEMBER"][scene],font=font(48,True),fill=accent)
    f=font(78,True)
    phrase_lines=wrapped(d,phrase,f,880)
    d.multiline_text((92,620),phrase_lines,font=f,fill="#FFFFFF",spacing=18)
    d.rounded_rectangle((92,1230,988,1515),radius=36,fill="#0C1C2A")
    cap=wrapped(d,speech,font(40),810)
    d.multiline_text((132,1280),cap,font=font(40),fill="#FFFFFF",spacing=11)
    for j in range(4):
        d.rounded_rectangle((92+224*j,1640,92+224*j+202,1658),radius=9,fill=accent if j<=scene else "#587082")
    im.save(path)

def stamp(seconds):
    ms=round(seconds*1000)
    h,ms=divmod(ms,3600000)
    m,ms=divmod(ms,60000)
    s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def render_lesson(lesson, output):
    slug,title,group,*scenes=lesson
    target=Path(output)/slug
    target.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="shorts-") as raw:
        temp=Path(raw)
        elapsed=0.0
        subtitles=[]
        for scene in range(4):
            phrase,speech=scenes[scene*2:scene*2+2]
            img,wav,clip=f"card{scene}.png",f"voice{scene}.wav",f"clip{scene}.mp4"
            card(temp/img,title,phrase,speech,group,scene)
            (temp/"speech.txt").write_text(speech,encoding="utf-8")
            run(["ffmpeg","-v","error","-y","-f","lavfi","-i","flite=textfile=speech.txt:voice=slt","-ar","48000","-ac","1",wav],temp)
            duration=math.ceil((float(probe(temp/wav)["format"]["duration"])+0.65)*30)/30
            run(["ffmpeg","-v","error","-y","-loop","1","-i",img,"-i",wav,"-vf","scale=1080:1920,format=yuv420p","-af","apad","-t",str(duration),"-r","30","-c:v","libx264","-preset","ultrafast","-crf","24","-threads","2","-c:a","aac","-b:a","96k","-ar","48000","-ac","1",clip],temp)
            subtitles.append(f"{scene+1}\n{stamp(elapsed)} --> {stamp(elapsed+duration)}\n{speech}\n")
            elapsed+=duration
            if scene==0:
                shutil.copyfile(temp/img,target/"cover.png")
        (temp/"concat.txt").write_text("\n".join(f"file 'clip{i}.mp4'" for i in range(4)))
        run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","concat.txt","-c","copy","-movflags","+faststart",str((target/"short.mp4").resolve())],temp)
    check=validate_video(target/"short.mp4")
    (target/"captions.srt").write_text("\n".join(subtitles),encoding="utf-8")
    metadata={"id":slug,"title":title+" | Everyday English #Shorts","description":"Practice one useful English phrase with examples and a short speaking exercise. Original AI-assisted educational draft.","tags":["English","Learn English","Speaking Practice","Shorts"],"language":"en","made_for_kids":False,"privacy":"private","ready_for_review":True,"approved_for_upload":False,"assets":{"script":"original project catalogue","visuals":"locally rendered original typography","voice":"FFmpeg flite synthetic voice","music":"none"},"quality":check}
    (target/"metadata.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf-8")
    return metadata

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--date",type=dt.date.fromisoformat,default=dt.datetime.now(ZoneInfo("Asia/Shanghai")).date())
    p.add_argument("--count",type=int,default=3)
    p.add_argument("--output",type=Path,default=Path("output/production"))
    p.add_argument("--plan-only",action="store_true")
    p.add_argument("--sample",action="store_true",help="Use first batch regardless of date; never publish.")
    a=p.parse_args()
    day=START if a.sample else a.date
    items=daily_lessons(day,a.count)
    a.output.mkdir(parents=True,exist_ok=True)
    if not items:
        (a.output/"status.json").write_text(json.dumps({"status":"catalogue_exhausted","message":"Add new original reviewed lessons. No repeats generated."}))
        print("Catalogue exhausted; no repeat uploads.")
        return
    result=[{"id":x[0],"title":x[1],"group":x[2],"scenes":list(x[3:])} for x in items] if a.plan_only else [render_lesson(x,a.output) for x in items]
    (a.output/"manifest.json").write_text(json.dumps({"date":day.isoformat(),"draft_only":True,"items":result},indent=2),encoding="utf-8")
    print(f"Produced {len(result)} draft(s). No video uploaded.")

if __name__=="__main__":
    main()
