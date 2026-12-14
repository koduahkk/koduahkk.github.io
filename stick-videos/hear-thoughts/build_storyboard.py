"""Storyboard for 'What if you could hear everyone's thoughts for 24 hours?' (Stickpothesis, ~9 min).

Written with the viral-video-loops method: every line closes a loop and opens the next.
Bubbles with think=True are thoughts: drawn as clouds, voiced, and the mouth stays still.
Extra fields read only by the aiTrends bridge (tools/build_shots.py): set, sfx, mood, glitch, alarm, from.
"""
import json
def C(who, x, **k): return dict(who=who, x=x, **k)
S = []
def shot(line, **k): S.append(dict(line=line, **k))
card = lambda line, heading, icon, **k: shot(line, scene="card", heading=heading, icon=icon, **k)
paper = lambda line, title, **k: shot(line, scene="paper", title=title, hide_title=True, **k)
def phone(line, frm, text, set_="bedroom", **k): shot(line, scene="warm", set=set_, icon={"kind": "phone", "from": frm, "text": text}, **k)
def B(who, text, **k): return dict(who=who, text=text, speak=True, **k)          # said out loud
def T(who, text, **k): return dict(who=who, text=text, speak=True, think=True, **k)  # thought
def face(who, f="neutral", scene="office", line="", **k):
    cu = dict(who=who, x=0.5, face=f)
    for key in ("facing", "label"):
        if key in k: cu[key] = k.pop(key)
    shot(line, scene=scene, closeup=cu, **k)

# ================= HOOK
shot("At seven A.M. tomorrow, your neighbor says good morning to you in the hallway.", scene="night", set="hallway", cast=[C("kim", 0.35, face="smile", pose="wave"), C("you", 0.68, facing=-1, face="sleepy")], mood=("mystery", 0.4))
face("kim", "smile", "night", "Her mouth never moved.", set="hallway", camera="punch")
face("kim", "smile", "night", set="hallway", bubbles=[T("kim", "Ugh. Him again.")])
card("For the next twenty four hours, you can hear what every person around you is thinking.", "", {"kind": "number", "text": "24|HOURS"})
card("Every secret. Every lie. Every single thing they really think about you.", "Every *secret*", {"kind": "crowd", "color": "#e0475b"})
face("you", "shocked", "warm", "And before midnight, you'll hear one thought that changes your whole life.", camera="push")
paper("And it won't come from the person you expect.", "What if you could *hear thoughts*?")
face("you", "thinking", "warm", "You'd think you'd want this. Knowing what people really think. No more guessing.")
paper("You're about to find out why nobody should have it.", "Be *careful*.")

# ================= RULES
shot("It starts at six fifty nine. You wake up to a voice in your bedroom.", scene="warm", clock="6:59 AM", cast=[C("you", 0.6, face="confused")])
face("you", "scared", "warm", "Nobody's there.")
shot("You check the closet. Under the bed. Nothing. But the voice keeps going, and it sounds worried.", scene="warm", cast=[C("you", 0.45, face="scared", pose="crouch")])
shot("It's coming through the wall. From your other neighbor, Mr. Patel, making breakfast.", scene="kitchen", cast=[C("patel", 0.5, face="thinking", pose="think")])
face("patel", "thinking", "kitchen", bubbles=[T("patel", "Did I turn off the stove? I definitely turned off the stove.")])
card("By eight A.M., you've figured out the rules.", "The *rules*", {"kind": "number", "text": "3|RULES"})
card("Rule one. You hear anyone within ten steps of you.", "Ten *steps*", {"kind": "text", "text": "10"})
card("Rule two. You can't turn it off.", "No *off switch*", {"kind": "xstamp", "text": "OFF"})
card("Rule three. They have no idea you can hear them.", "They *don't know*", "crowd")
paper("Rule three is going to matter. A lot.", "Remember *rule three*.")

# ================= PUBLIC: escalating
shot("Seven forty. The bus stop.", scene="street", clock="7:40 AM", cast=[C("kid", 0.2, face="happy"), C("lady", 0.42, face="neutral"), C("busman", 0.62, face="worried"), C("you", 0.85, facing=-1, face="nervous")], mood=("playful", 0.4))
face("kid", "joy", "street", bubbles=[T("kid", "If I was a dinosaur, I would eat the bus.")])
face("lady", "neutral", "street", "The woman next to you has had the same song stuck in her head since Tuesday.")
face("lady", "smile", "street", bubbles=[T("lady", "Doo doo doo, da da, doo doo doo...")])
face("busman", "worried", "street", bubbles=[T("busman", "Late again. She's going to fire me.")])
card("And everyone, everyone, is thinking about food.", "Always *food*", {"kind": "text", "text": "LUNCH?"})
shot("At the coffee shop, the barista gives you the biggest smile you've ever seen.", scene="city", cast=[C("barista", 0.4, face="joy", pose="wave"), C("you", 0.66, facing=-1, face="happy")])
face("barista", "joy", "city", bubbles=[B("barista", "Have an amazing day!")])
face("barista", "joy", "city", bubbles=[T("barista", "I hope you trip on the way out.")])
face("you", "shocked", "city", "You don't trip. But you watch your feet the whole way to the door.")
card("People smile at you all day long. Now you're going to find out what's behind every single one.", "Behind the *smile*", {"kind": "gauge", "text": "FAKE"})
face("you", "smirk", "warm", "And right now, you're wondering what your friends really think of you. Hold that thought. You'll find out who should be worried.")

# ================= OFFICE
shot("Nine A.M. The Monday meeting.", scene="office", clock="9:00 AM", cast=[C("boss", 0.22, face="happy", pose="present"), C("mike", 0.48, face="nervous"), C("dana", 0.66, face="neutral"), C("you", 0.85, facing=-1, face="nervous")], props=[{"kind": "board", "x": 0.36, "text": "THE BIG PLAN"}])
face("boss", "happy", "office", bubbles=[B("boss", "This plan is going to change everything!")])
face("boss", "happy", "office", bubbles=[T("boss", "I have absolutely no idea what this plan is.")])
face("dana", "neutral", "office", bubbles=[T("dana", "Two more weeks. Then I'm free.")])
face("you", "surprised", "office", "Dana from marketing is quitting. Nobody knows. Except you.")
face("mike", "nervous", "office", bubbles=[T("mike", "Please don't let him find out about the email.")])
face("mike", "nervous", "office", "Mike from accounting is hiding something. And he's sweating straight through his shirt.", camera="push")
face("boss", "thinking", "office", "And then the boss glances at you.", bubbles=[T("boss", "Is he the one stealing my yogurt?")])
face("you", "nervous", "office", "You are the one stealing his yogurt.")
card("Twelve people in that room. Eleven of them are thinking about lunch.", "", {"kind": "number", "text": "11|THINKING ABOUT LUNCH"})
face("you", "smirk", "office", "So you try something.")
face("boss", "happy", "office", bubbles=[B("boss", "Any questions?")])
face("you", "smirk", "office", bubbles=[B("you", "Just one. What is the plan, exactly?")])
face("boss", "shocked", "office", bubbles=[T("boss", "How does he KNOW?!")], camera="punch")
card("Ten minutes later, you're in his office, explaining his own plan to him.", "You *explain* it", "gears")
card("By lunch, you're running the whole project.", "Running the *project*", "chart_up")
shot("On your way out, you pass Ben. The quiet guy from IT who never says a word to anyone.", scene="office", cast=[C("ben", 0.4, face="neutral"), C("you", 0.68, facing=-1, face="happy")])
face("ben", "sad", "office", bubbles=[T("ben", "Maybe someone will ask me to lunch today. Maybe.")])
face("you", "smile", "office", "Three years you've sat next to Ben. You had no idea.")
shot("", scene="office", cast=[C("you", 0.4, face="smile", pose="wave"), C("ben", 0.64, facing=-1, face="surprised")], bubbles=[B("you", "Hey Ben. Want to grab lunch?")])
face("ben", "joy", "office", bubbles=[T("ben", "Don't cry. Don't cry. Don't cry.")])

# ================= PATTERN INTERRUPT: the noise
shot("Then you step outside for lunch.", scene="city", clock="12:00 PM", cast=[C("you", 0.5, face="happy")], mood=("tension", 0.5))
card("Downtown. Lunch rush. Three hundred people within ten steps.", "", {"kind": "number", "text": "300|VOICES"}, alarm=True)
card("Three hundred thoughts. All at the same time.", "*Three hundred* voices", {"kind": "crowd", "color": "#e0475b"}, sfx=[(0.0, "murmur", -6, 3.0)])
card("Someone's rent is late. Someone's mom is in the hospital. Someone just fell in love on the escalator.", "*Everyone's* problems", {"kind": "heart"})
card("And somebody, somewhere, is still humming that same song.", "Doo doo *doo*", {"kind": "text", "text": "♪"})
shot("It's like a stadium inside your skull.", scene="city", closeup=dict(who="you", x=0.5, face="scared"), camera="punch", sfx=[(0.0, "glitch", -10)])
paper("Nobody warned you about rule four.", "Rule *four*.", glitch=True, sfx=[(0.0, "glitch", -8)])
card("The more people around you, the louder it gets. And it never, ever stops.", "*Louder*", {"kind": "gauge", "text": "VOLUME"})
shot("You run until it's quiet. An empty park. Finally. Silence.", scene="street", cast=[C("you", 0.55, from_x=-0.15, face="sad")], mood=("calm", 0.3))
shot("Almost silence. There's one thought nearby.", scene="street", cast=[C("patel", 0.3, face="neutral"), C("you", 0.7, facing=-1, face="sleepy")])
face("patel", "neutral", "street", "Mr. Patel, from next door, on his lunch walk.", bubbles=[T("patel", "I'm sure I turned off the stove.")])
paper("He did not turn off the stove.", "He did *not*.", sfx=[(0.0, "stinger", -8)])
shot("You run home faster than you have ever run in your life.", scene="street", cast=[C("you", 0.6, from_x=-0.2, face="determined")], mood=("action", 0.45), sfx=[(0.1, "footstep", -10), (0.4, "footstep", -10), (0.7, "footstep", -10)])
shot("There's smoke coming out from under his door.", scene="night", set="hallway", cast=[C("you", 0.55, face="shocked")], sfx=[(0.3, "riser", -12, 1.5)])
card("Two minutes later, the fire's out. His apartment is fine.", "Fire's *out*", {"kind": "number", "text": "2|MINUTES"})
shot("", scene="street", cast=[C("patel", 0.38, face="shocked", pose="handsOnHead"), C("you", 0.65, facing=-1, face="nervous")], bubbles=[B("patel", "How did you KNOW?")])
face("you", "nervous", "street", bubbles=[B("you", "Lucky guess.")])
face("patel", "joy", "street", bubbles=[T("patel", "I'm going to bake this kid a cake. A big one.")])
face("you", "worried", "street", "Rule three. They have no idea. And you'd better keep it that way.", mood=("mystery", 0.4))

# ================= RILEY: the one person you can't hear
shot("Three P.M. You go to meet the one person whose thoughts you actually want to hear.", scene="city", clock="3:00 PM", cast=[C("you", 0.5, face="happy")], mood=("hopeful", 0.35))
shot("Riley. Your girlfriend of two years.", scene="warm", icon={"kind": "photo", "text": "Our first date", "who": ["you", "riley"], "adult": True})
shot("She's waiting outside the bakery. She waves.", scene="city", cast=[C("riley", 0.3, face="joy", pose="wave"), C("you", 0.75, facing=-1, face="happy")])
face("you", "happy", "city", "You step closer. Ten steps. Five steps. Two. And you hear...")
face("riley", "smile", "city", "Nothing.", camera="punch", sfx=[(0.0, "stinger", -8)], mood=("mystery", 0.45))
paper("Nothing at all.", "*Silence*.")
shot("She's smiling. Talking. Laughing at your jokes. And inside her head, there is no sound at all.", scene="city", cast=[C("riley", 0.4, face="joy", pose="explain"), C("you", 0.62, facing=-1, face="confused")])
card("Every other person on Earth is loud. Riley is completely silent.", "Only *Riley*", {"kind": "text", "text": "0"})
face("you", "confused", "city", "Why can you hear everyone except her?")
face("riley", "confused", "city", bubbles=[B("riley", "You okay? You look weird.")])
face("you", "nervous", "city", bubbles=[B("you", "Yeah. Just tired.")])
face("riley", "neutral", "city", "And she looks at you like she knows you're lying.", camera="push")
face("you", "worried", "city", "Two years together, and you've never once wondered what she was thinking. She always just... knew.")

# ================= HER FAMILY KNOWS
shot("So you listen to the people around her instead. Six P.M. Dinner at her parents' house.", scene="kitchen", clock="6:00 PM", cast=[C("linda", 0.2, face="happy"), C("frank", 0.4, face="neutral"), C("riley", 0.6, face="smile"), C("you", 0.8, facing=-1, face="nervous")], props=[{"kind": "dinner_table", "x": 0.5, "layer": "front"}], mood=("tension", 0.4))
face("linda", "happy", "kitchen", bubbles=[B("linda", "So good to see you, sweetheart!")])
face("linda", "happy", "kitchen", bubbles=[T("linda", "Poor thing. He still doesn't know.")])
face("frank", "neutral", "kitchen", bubbles=[T("frank", "She has to tell him tonight. She can't keep hiding it.")])
face("frank", "smile", "kitchen", bubbles=[T("frank", "He seems nice. Much nicer than the last one.")])
face("you", "worried", "kitchen", "Doesn't know what? Hiding what?", camera="push")
shot("Then her best friend Tasha shows up with dessert.", scene="kitchen", cast=[C("tasha", 0.3, from_x=-0.1, face="happy", pose="hold"), C("you", 0.7, facing=-1, face="nervous")])
face("tasha", "nervous", "kitchen", bubbles=[T("tasha", "Did she tell him yet? He's going to freak out.")])
card("Everyone in that house knows a secret about Riley. Everyone except you.", "*Everyone* knows", {"kind": "crowd", "color": "#e0475b"})
card("A secret they've kept for her whole life.", "A *secret*", {"kind": "xstamp", "text": "TELL HIM"})
face("you", "thinking", "kitchen", "And you start putting it together.")
card("She always knows you're sad before you say a word.", "She *always* knows", {"kind": "heart"})
phone("She always orders your food before you've decided what you want.", "Riley", "Ordered your usual. Extra pickles.", set_="kitchen")
card("Once, she answered a question you never asked out loud.", "She *answers*", {"kind": "text", "text": "?!"})
face("you", "shocked", "kitchen", "Something is very wrong.", camera="punch")
paper("Or very, very right.", "Or very *right*?")

# ================= MID-POINT RE-HOOK
shot("On the drive home, Riley holds your hand. Silent.", scene="night", set="bedroomNight", cast=[C("riley", 0.42, face="neutral"), C("you", 0.6, facing=-1, face="worried")], mood=("sad", 0.35))
face("riley", "sad", "night", set="bedroomNight", bubbles=[B("riley", "Can we talk tonight? Before midnight.")])
card("Before midnight. Exactly when your twenty four hours run out.", "Before *midnight*", {"kind": "number", "text": "12:00|AM"})
face("you", "shocked", "night", "How does she know about midnight?", set="bedroomNight", camera="punch")
face("you", "worried", "night", "You never told anyone about the twenty four hours. Not one person.", set="bedroomNight")
phone("While you wait, your phone buzzes. It's Mike.", "Mike", "The boss found my email. The one where I called him a potato.", set_="bedroomNight")
phone("He made it his profile picture.", "Mike", "He made it his profile picture. 🥔", set_="bedroomNight")
phone("Then Dana.", "Dana", "Quit today. Opening a bakery. You're the first to know.", set_="bedroomNight")
phone("Then your boss.", "Boss", "You saved my job today. I owe you.", set_="bedroomNight")
face("you", "smile", "night", "Every secret you heard today turned out fine.", set="bedroomNight")
paper("Except one.", "Except *one*.")

# ================= THE REVEAL
shot("Eleven P.M. Riley sits down across from you.", scene="night", clock="11:00 PM", cast=[C("riley", 0.38, face="nervous"), C("you", 0.62, facing=-1, face="nervous")], mood=("mystery", 0.45))
face("riley", "nervous", "night", bubbles=[B("riley", "I need to tell you something. You'll think I'm crazy.")])
face("you", "worried", "night", "You hold your breath.", camera="push", sfx=[(0.2, "heartbeat", -10)])
face("riley", "sad", "night", bubbles=[B("riley", "I can hear what people think.")])
paper("She can hear thoughts.", "She hears *thoughts*.", sfx=[(0.0, "impact", -6)])
face("riley", "sad", "night", bubbles=[B("riley", "I always could. Since I was a little girl.")])
card("Her parents know. Tasha knows. They've kept it secret her whole life.", "Her *secret*", "crowd")
face("riley", "sad", "night", bubbles=[B("riley", "When I was seven, I heard what my teacher really thought of me. I never told anyone again.")])
card("It explains everything. Why she hates malls. Why she never goes to concerts. Why she always wants to stay home, just the two of you.", "It *explains* everything", {"kind": "xstamp", "text": "CONCERTS"})
face("riley", "worried", "night", bubbles=[B("riley", "But this morning, at six fifty nine, it just stopped.")])
face("riley", "sad", "night", bubbles=[B("riley", "And at the bakery, you looked at me like you'd never seen me before.")])
face("you", "shocked", "night", "Six fifty nine. The exact second yours started.", camera="punch")
card("It didn't start in you. It moved. From her, to you. For one day.", "It *moved*", {"kind": "loop", "a": "RILEY", "b": "YOU"})
face("riley", "worried", "night", bubbles=[B("riley", "It happened once before. To my mom. Exactly twenty four hours.")])
face("you", "surprised", "night", "That's how she knew about midnight. And why her mom kept thinking, poor thing.")
face("you", "thinking", "night", "That's why she's the only one you can't hear. You're holding her gift.")
face("riley", "smile", "night", bubbles=[B("riley", "You can hear them now. Can't you?")])
face("you", "sad", "night", bubbles=[B("you", "All day. Everyone.")])
face("riley", "sad", "night", bubbles=[B("riley", "Then you know how loud it is.")])
card("Every fake smile. Every 'I hope you trip'. Every crowded street. Every day of her life.", "*Every* day", {"kind": "gauge", "text": "NOISE"}, mood=("sad", 0.35))
face("riley", "smile", "night", bubbles=[B("riley", "Being near you was the only time it felt quiet.")])
face("you", "nervous", "night", "Which means, for two years, she's heard every thought you've had about her.", camera="push")
paper("Every. Single. One.", "*Every* thought.")
face("you", "nervous", "night", "Including the one about her cooking.")
face("riley", "smirk", "night", bubbles=[B("riley", "Especially the one about my cooking.")])
card("But everything else you thought about her, for two years, was kind.", "*Kind*. Every time.", {"kind": "heart"})
face("riley", "joy", "night", bubbles=[B("riley", "That's why I stayed.")])
face("you", "sad", "night", "All day you heard people say one thing and think another. She's lived with that since she was seven.")

# ================= THE ENDING: one thought, on purpose
card("Eleven fifty eight. Two minutes until her gift goes back to her.", "", {"kind": "number", "text": "11:58|PM"}, alarm=True, mood=("hopeful", 0.4))
face("you", "thinking", "night", "You spent all day hearing what people really think.")
face("you", "smile", "night", "Some people would use a day like this to get rich. You used it to find out who people really are.")
card("And most people aren't cruel. They're tired, and hungry, and scared, and not sure they turned off the stove.", "People are just *people*", "crowd")
face("you", "determined", "night", "In two minutes, she'll hear your thoughts again. So you think one thing. As loud as you can.", camera="push")
face("you", "determined", "night", bubbles=[T("you", "Will you marry me?")], sfx=[(0.1, "shimmer", -10)])
card("Midnight.", "", {"kind": "number", "text": "12:00|AM"}, sfx=[(0.2, "clock", -12)])
face("riley", "shocked", "night", "Riley's eyes go wide.", camera="punch")
face("riley", "joy", "night", bubbles=[B("riley", "Yes! Obviously, yes!")], mood=("triumph", 0.45))
shot("", scene="night", cast=[C("riley", 0.42, face="joy", pose="cheer"), C("you", 0.6, facing=-1, face="joy", pose="cheer")], sfx=[(0.0, "cheer", -12)])
shot("The next morning, you close your door quietly. Mrs. Kim smiles at you. You'll never know what she's thinking. And that's fine.", scene="night", set="hallway", cast=[C("kim", 0.35, face="smile"), C("you", 0.68, facing=-1, face="happy")])
shot("You leave the barista a twenty dollar tip.", scene="city", cast=[C("barista", 0.4, face="shocked"), C("you", 0.66, facing=-1, face="smile")])
shot("And you have lunch with Ben. Every Monday.", scene="office", cast=[C("ben", 0.4, face="joy"), C("you", 0.62, facing=-1, face="happy")])

# ================= CLIFFHANGER + CTA
shot("But at exactly midnight, as the voices fade out of your head, you hear one last thought.", scene="night", closeup=dict(who="you", x=0.5, face="surprised"), mood=("dark", 0.5))
face("you", "scared", "night", "Not Riley's. Not anyone in the room.")
shot("It's coming from the street outside.", scene="city", set="cityNight", cast=[C("stranger", 0.5, face="neutral", facing=-1)], sfx=[(0.2, "riser", -12, 1.5)])
shot("", scene="city", set="cityNight", closeup=dict(who="stranger", x=0.5, face="smirk"), bubbles=[T("stranger", "Two of them now. Interesting.")], sfx=[(0.0, "stinger", -6)])
paper("So who else can hear?", "Who *else*?", glitch=True)
paper("If you could hear one person's thoughts for a day, whose would you pick? Tell me in the comments.", "Whose *thoughts*?", mood=("tension", 0.4))
shot("And subscribe. Because next week, we find out who was listening.", scene="paper", end=dict(title="Part *two*?"))

sb = {
  "title": "What if you could hear everyone's thoughts?",
  "res": "1920x1080", "fps": 30,
  "voice": {"engine": "elevenlabs", "voice_id": "Xb7hH8MSUJpSbSDYk0k2", "stability": 0.55, "style": 0.15,  # narrator: Alice
            "cast": {"m": ["TX3LPaxmHKxFdv7VOQHJ"], "f": ["cgSgspJ2msm6clMCkdW9"]},  # Liam (male), Jessica (female)
            "espeak_voice": "en-us+m3", "wpm": 180, "pitch": 30},
  "music": "auto", "pad": 0.15,
  "characters": {
    "you": {"hair": "curly", "shirt": "#8fb3e0"},
    "riley": {"hair": "ponytail", "shirt": "#f2b31a", "voice_type": "f"},
    "kim": {"hair": "bun", "shirt": "#5aa6a0", "voice_type": "f"},
    "patel": {"hair": "bald", "glasses": True, "shirt": "#c27c3a", "voice_type": "m"},
    "kid": {"hair": "spiky", "shirt": "#6bc46b", "voice_type": "m"},
    "lady": {"hair": "bun", "shirt": "#d86aa8", "voice_type": "f"},
    "busman": {"hair": "cap", "shirt": "#7a7a8a", "voice_type": "m"},
    "barista": {"hair": "ponytail", "shirt": "#7b4a2e", "voice_type": "f"},
    "boss": {"hair": "bald", "glasses": True, "jacket": "#24222c", "tie": "#d64a33", "voice_type": "m"},
    "mike": {"hair": "afro", "shirt": "#3fb950", "voice_type": "m"},
    "dana": {"hair": "bun", "shirt": "#8a5ad6", "voice_type": "f"},
    "linda": {"hair": "bun", "glasses": True, "shirt": "#f29ac0", "voice_type": "f"},
    "frank": {"hair": "bald", "shirt": "#4a6fa5", "voice_type": "m"},
    "tasha": {"hair": "ponytail", "shirt": "#e84393", "voice_type": "f"},
    "stranger": {"hair": "bald", "jacket": "#1a1a22", "voice_type": "m"},
  },
  "shots": S,
}
json.dump(sb, open("storyboard.json", "w"), indent=1)
words = sum(len(s["line"].split()) for s in S); spoken = sum(len(b["text"].split()) for s in S for b in s.get("bubbles", []))
print(len(S), "shots,", words, "narration words,", spoken, "character words, est", round((words + spoken) / 175, 1), "min")
