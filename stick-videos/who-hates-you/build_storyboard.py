"""Builds storyboard.json for 'What if a number above your head showed how many people secretly hate you?'"""
import json
def C(who, x, **k): return dict(who=who, x=x, **k)
S = []
def shot(line, **k): S.append(dict(line=line, **k))
card = lambda line, heading, icon, **k: shot(line, scene="card", heading=heading, icon=icon, **k)
paper = lambda line, title, **k: shot(line, scene="paper", title=title, hide_title=True, **k)

# ---------------- HOOK (open the big loop + promise)
paper("Tomorrow, you wake up with a number floating above your head.", "What if *everyone* could see it?")
shot("It shows exactly how many people secretly hate you.", scene="warm", closeup=dict(who="you", x=0.5, face="shocked", tag="3"), camera="push", focus=[0.5, 0.35])
shot("Yours says three.", scene="warm", closeup=dict(who="you", x=0.5, face="worried", sweat=True, tag="3"), camera="punch", focus=[0.5, 0.3])
card("By the end of this video, you'll know all three. The last one hurts the most.", "Who are *they*?", {"kind": "crowd", "color": "#e0475b"})
# ---------------- RULES
shot("Monday, seven A.M. Eight billion people wake up to it.", scene="city", clock="MONDAY 7:00 AM", focus=[0.5, 0.4])
card("Every person on Earth. No exceptions.", "Everyone gets *one*", "crowd")
card("It doesn't tell you who. Only how many.", "No *names*", {"kind": "xstamp", "text": "NAMES"})
card("Not annoyed. Not jealous. Only real, quiet hate.", "Only *real* hate", {"kind": "gauge", "text": "HATE"})
card("And it updates live.", "It updates *live*", {"kind": "phone", "text": "Your number just changed."})
card("And you can't hide it.", "No way to *hide*", {"kind": "xstamp", "text": "HAT"})
# ---------------- PUBLIC
shot("You step outside. And right now, you're guessing what your own number would be.", scene="street", cast=[C("you", 0.6, from_x=1.1, facing=-1, face="nervous", tag="3")])
shot("Your neighbor, who mows his lawn at six A.M.? Zero.", scene="street", cast=[C("neighbor", 0.4, face="happy", pose="wave", tag="0"), C("you", 0.7, facing=-1, face="shocked", tag="3")])
shot("Zero. Somehow.", scene="street", closeup=dict(who="you", x=0.5, face="shocked", mark="?"), camera="punch")
shot("But the sweet old lady who bakes cookies for the whole street? Forty seven.", scene="street", cast=[C("grandma", 0.45, face="happy", tag="47"), C("you", 0.75, facing=-1, face="shocked", tag="3")], props=[{"kind": "door", "x": 0.18}])
shot("Nobody knows why. Yet.", scene="street", closeup=dict(who="grandma", x=0.5, face="grin", tag="47"), camera="push")
shot("By eight A.M., an influencer with forty million followers checks hers.", scene="city", clock="8:00 AM", cast=[C("influencer", 0.5, face="happy", pose="hips")])
shot("Two million.", scene="city", closeup=dict(who="influencer", x=0.5, face="shocked", tag="2M"), camera="punch")
shot("A presidential candidate's number barely fits above his head.", scene="night", closeup=dict(who="politician", x=0.5, face="nervous", sweat=True, tag="48,000,000"))
card("Because the world runs on one thing. Pretending we like each other.", "Humans run on *pretending*", "gears")
card("And in one morning, pretending is over.", "Pretending is *over*", {"kind": "gauge", "text": "SOCIETY"})
# ---------------- PATTERN INTERRUPT: the rules twist
paper("But then, something nobody expected.", "Then it gets *weird*.")
shot("A man yells at a waiter. His number goes from five, to six.", scene="street", cast=[C("yeller", 0.35, pose="point", face="angry", tag="5", tag_to="6", tag_at=1.8, mark="anger"), C("waiter", 0.68, facing=-1, face="sad")])
shot("Everyone saw it.", scene="street", closeup=dict(who="yeller", x=0.5, face="shocked", sweat=True, tag="6"), camera="punch")
card("Within an hour, people figure it out. Be kind, and it goes down.", "Kindness *works*", "heart")
card("By ten A.M., companies are hiring based on it.", "New *rules*", {"kind": "phone", "text": "Now hiring. Max number: 2"})
# ---------------- WORK STORY (suspect #1)
shot("At work, your boss gives his usual Monday speech.", scene="office", clock="9:00 AM", cast=[C("boss", 0.28, pose="present", face="happy", tag="212"), C("you", 0.78, facing=-1, face="blank", tag="3")], props=[{"kind": "board", "x": 0.52, "text": "Monday goals"}])
shot("His number is two hundred and twelve.", scene="office", closeup=dict(who="boss", x=0.5, face="grin", tag="212"), camera="push")
shot("Then you notice. Everyone is staring at you.", scene="office", cast=[C("mike", 0.2, face="blank", tag="1"), C("coworker", 0.45, face="shocked", tag="2"), C("you", 0.75, facing=-1, face="nervous", sweat=True, tag="3")])
shot("You're the nice one. And your number is three.", scene="office", closeup=dict(who="you", x=0.5, face="nervous", sweat=True, tag="3"), camera="push")
card("So who here hates you?", "Suspect *number one*", {"kind": "text", "text": "?", "color": "#fac740"})
shot("Mike, from accounting, won't look at you.", scene="office", closeup=dict(who="mike", x=0.5, face="blank", facing=-1, tag="1"))
shot("And then you remember.", scene="office", closeup=dict(who="you", x=0.5, face="worried"), camera="punch")
shot("Last year, Mike pitched an idea. You presented it. As yours.", scene="office", cast=[C("you", 0.25, pose="present", face="smug"), C("boss", 0.78, facing=-1, face="grin")], props=[{"kind": "board", "x": 0.5, "text": "My idea"}])
card("You got promoted. He didn't.", "You got *promoted*", "chart_up")
shot("So you finally say it.", scene="office", cast=[C("you", 0.38, face="nervous", tag="3"), C("mike", 0.65, facing=-1, face="blank")], bubble=dict(who="you", text="It was your idea. I'm sorry.", at=0.6))
shot("He stares at you for a long time.", scene="office", closeup=dict(who="mike", x=0.5, face="sad", facing=-1), bubble=dict(who="mike", text="...thanks.", at=1.2), camera="push")
shot("Then your number flips. Three. Two.", scene="office", closeup=dict(who="you", x=0.5, face="shocked", tag="3", tag_to="2", tag_at=1.5), camera="punch")
card("One down. Two to go.", "", {"kind": "number", "text": "2|LEFT"})
# ---------------- small loop closed (the cookie lady)
shot("At lunch, you find out why the cookie lady has forty seven.", scene="street", clock="12:00 PM", cast=[C("grandma", 0.4, pose="point", face="angry", tag="47"), C("neighbor", 0.7, facing=-1, face="worried", tag="0")])
shot("She runs the neighborhood association.", scene="street", closeup=dict(who="grandma", x=0.5, face="smug", tag="47"), bubble=dict(who="grandma", text="Your grass is too tall.", at=0.3))
# ---------------- SUSPECT #2
paper("But who else hates you?", "Who's *number two*?")
shot("You go through every name you know.", scene="street", cast=[C("you", 0.5, from_x=-0.1, face="worried", tag="2", mark="dots")])
card("Your mom. Your sister. Your best friend, Sam. Your ex.", "The *list*", {"kind": "phone", "text": "Mom. Sister. Sam. Jordan (ex)"})
shot("Your ex.", scene="street", closeup=dict(who="you", x=0.5, face="worried", tag="2"), camera="punch")
shot("You and Jordan dated for two years.", scene="warm", icon={"kind": "photo", "text": "Summer, 2021", "size": 0.55})
card("Then one night, you stopped answering. No goodbye.", "You *ghosted*", {"kind": "phone", "text": "Jordan: are you okay? Read 9:41 PM"})
shot("So you call, for the first time in three years.", scene="night", closeup=dict(who="you", x=0.5, face="nervous", pose="think", tag="2"), bubble=dict(who="you", text="Jordan... it's me.", at=1.2))
shot("Silence. And then,", scene="kitchen", closeup=dict(who="jordan", x=0.5, face="blank", facing=-1, label="Jordan"), camera="push")
shot("three years, and you call now?", scene="kitchen", closeup=dict(who="jordan", x=0.5, face="angry", facing=-1), bubble=dict(who="jordan", text="Three years. And you call NOW?", at=0.2))
shot("You tell the truth. You were scared.", scene="night", closeup=dict(who="you", x=0.5, face="sad"), bubble=dict(who="you", text="I was scared. I'm sorry.", at=0.4))
shot("Jordan hangs up.", scene="kitchen", closeup=dict(who="jordan", x=0.5, face="sad", facing=-1), camera="static")
shot("You look up. Still two.", scene="night", closeup=dict(who="you", x=0.5, face="sad", tag="2"), camera="push")
paper("Some people don't forgive. But that still leaves one more.", "Not everyone *forgives*.")
# ---------------- SUSPECT #3 (the big loop)
shot("That night, your best friend Sam comes over.", scene="kitchen", clock="8:00 PM", cast=[C("sam", 0.3, face="happy", pose="hold", tag="0", label="Sam"), C("you", 0.7, facing=-1, face="blank", tag="2")], props=[{"kind": "dinner_table", "x": 0.5, "layer": "front"}])
shot("You can't take it anymore. You ask.", scene="kitchen", closeup=dict(who="you", x=0.5, face="nervous", sweat=True, facing=-1), bubble=dict(who="you", text="Be honest. Is it you?", at=0.6))
shot("Sam laughs.", scene="kitchen", closeup=dict(who="sam", x=0.5, face="grin", tag="0"), bubble=dict(who="sam", text="Never. Not even once.", at=0.4))
shot("And you believe it. Sam has never lied to you.", scene="kitchen", closeup=dict(who="sam", x=0.5, face="happy", tag="0"), camera="static")
card("So who is it? You've checked everyone.", "Then *who*?", {"kind": "crowd", "color": "#e0475b"})
paper("Almost everyone.", "Almost *everyone*.")
shot("At midnight, you brush your teeth and look in the mirror.", scene="night", clock="12:00 AM", cast=[C("you", 0.32, face="blank", tag="2"), C("you", 0.7, y=0.8, scale=1.25, facing=-1, face="blank")], props=[{"kind": "mirror", "x": 0.7, "y": 0.83}])
shot("And you start listing everything you hate about the person staring back.", scene="night", closeup=dict(who="you", x=0.5, face="blank", tag="2"), camera="push")
card("Not smart enough. Not brave enough. Too late for everything.", "The *list*", {"kind": "phone", "text": "Not smart enough. Not brave enough. Too late."})
shot("And it hits you.", scene="night", cast=[C("you", 0.32, face="sad"), C("you", 0.7, y=0.8, scale=1.25, facing=-1, face="sad")], props=[{"kind": "mirror", "x": 0.7, "y": 0.83}], camera="punch", focus=[0.5, 0.4])
paper("The third person who secretly hates you, is you.", "Number three is *you*.")
shot("So you say the only thing that's worked today.", scene="night", closeup=dict(who="you", x=0.5, face="sad", tag="2"), bubble=dict(who="you", text="I'm sorry.", at=1.0))
shot("And the number drops. Two. One.", scene="night", closeup=dict(who="you", x=0.5, face="happy", tag="2", tag_to="1", tag_at=1.4), camera="push")
paper("One left. Jordan. And you can live with that.", "One *left*.")
shot("You go to bed lighter than you've felt in years.", scene="warm", cast=[C("you", 0.5, face="happy", tag="1")], props=[{"kind": "bed", "x": 0.25}])
# ---------------- CLIFFHANGER (leave the loop open) + CTA
card("Then, at eleven fifty nine,", "", {"kind": "number", "text": "11:59|PM"})
shot("the number above your head changes. Two.", scene="night", closeup=dict(who="you", x=0.5, face="shocked", tag="1", tag_to="2", tag_at=1.3), camera="punch")
paper("Someone new just started hating you.", "Someone *new*.")
shot("And whoever it is, just knocked on your front door.", scene="night", cast=[C("you", 0.65, facing=-1, face="shocked", sweat=True, tag="2", mark="!")], props=[{"kind": "door", "x": 0.25}], camera="push", focus=[0.3, 0.5])
paper("What would your number say? Be honest. Tell me in the comments.", "What would *yours* say?")
paper("Want to know who's at the door? Subscribe. Part two is coming.", "Part *two*?")

sb = {
  "title": "What if you could see who secretly hates you?",
  "res": "1920x1080", "fps": 30,
  "voice": {"engine": "espeak", "espeak_voice": "en-us+m3", "wpm": 180, "pitch": 30},
  "music": "auto", "pad": 0.15,
  "characters": {
    "you": {"hair": "curly", "shirt": "#8fb3e0"},
    "neighbor": {"hair": "cap", "hat_color": "#3a7d5c", "shirt": "#e3c16f", "pants": "#4a4a52"},
    "grandma": {"hair": "bun", "shirt": "#b58cc9", "skirt": True, "glasses": True},
    "influencer": {"hair": "ponytail", "hair_color": "#2a1a12", "shirt": "#f27bb0", "pants": "#2d2d3a"},
    "politician": {"hair": "bald", "jacket": "#1f2d4f", "shirt": "#f2f2f2", "tie": "#2f6fd1", "pants": "#1f2d4f"},
    "yeller": {"hair": "cap", "hat_color": "#c0392b", "shirt": "#d35f3c", "pants": "#3b3b40"},
    "waiter": {"hair": "bald", "shirt": "#ffffff", "jacket": "#202024", "pants": "#202024"},
    "boss": {"hair": "bald", "glasses": True, "jacket": "#2b2d3a", "shirt": "#f2f2f2", "tie": "#c0392b", "pants": "#2b2d3a"},
    "coworker": {"hair": "bun", "jacket": "#d9a531", "shirt": "#f5efe0", "pants": "#3a2f25"},
    "mike": {"hair": "afro", "shirt": "#5aa469", "pants": "#2f3a2f"},
    "jordan": {"hair": "long", "hair_color": "#5b3a29", "shirt": "#e07a5f"},
    "sam": {"hair": "cap", "hat_color": "#1f8a8a", "shirt": "#f0a23b", "pants": "#33334a"}
  },
  "shots": S,
}
json.dump(sb, open("storyboard.json", "w"), indent=1)
print(len(S), "shots,", sum(len(s["line"].split()) for s in S), "words")
