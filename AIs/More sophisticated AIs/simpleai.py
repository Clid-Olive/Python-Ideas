import ast
import collections
import datetime
import difflib
import operator
import random
import re

KNOWLEDGE_BASE = {
    "who are you": (
        "I am a multi-layer pure Python AI running with zero external libraries."
    ),
    "how do you work": (
        "I combine a safe math engine, fuzzy Q&A memory, context tracking, and a"
        " Markov text generator."
    ),
    "what is python": (
        "Python is a high-level programming language known for clean syntax and"
        " powering everything from web servers to AI."
    ),
    "why is the sky blue": (
        "Sunlight scatters off gases in Earth's atmosphere, and blue light"
        " scatters more strongly because it travels in shorter waves."
    ),
    "how far is the moon": (
        "The Moon is about 238,855 miles away from Earth on average."
    ),
    "what is the speed of light": (
        "Light travels at roughly 186,282 miles per second in a vacuum."
    ),
    "how many hearts does an octopus have": (
        "An octopus has three hearts: two pump blood to the gills and one pumps"
        " it to the rest of the body."
    ),
    "what is the largest planet": (
        "Jupiter is the largest planet in our solar system—more than 1,300"
        " Earths could fit inside it."
    ),
    "how do i get better at coding": (
        "Build small projects from scratch, read error messages carefully, and"
        " break big problems into tiny steps."
    ),
    "give me a fun fact": (
        "Honey never spoils—archaeologists have found 3,000-year-old pots of"
        " honey in Egyptian tombs that are still edible."
    ),
}

TRAINING_TEXT = """
Hey, how is your day going so far?
Honestly, it has been pretty chill, just trying to stay awake and get a few things done.
What are you up to right now?
Nothing much, just sitting around and messing with some code on my computer.
Do you have any big plans for the weekend?
Not really, I might just catch up on sleep and watch a couple of movies.
Have you eaten anything good today?
I grabbed a quick sandwich earlier, though I am already thinking about dinner.
Why do you look so tired today?
I stayed up way too late last night scrolling on my phone and totally lost track of time.
Can you help me figure something out real quick?
Sure thing, tell me what is going on and we can work through it together.
What kind of music do you usually listen to?
It depends on my mood, but mostly indie, hip hop, or whatever pops up on my playlist.
Do you prefer staying in or going out on Friday nights?
Definitely staying in, ordering some food, and relaxing without having to deal with crowds.
How long have you been working on this project?
Just a couple of days, so it is still pretty rough around the edges.
I feel like this week has been dragging on forever.
Tell me about it, it feels like it should already be Friday by now.
I am trying to learn something new, but it is harder than I expected.
That is totally normal at the beginning, just stick with it for a few days and it will click.
My computer keeps freezing every time I open too many tabs.
Sounds like you need to restart it and close whatever is running in the background.
I cannot decide what to watch tonight.
You should put on a good comedy or an action movie so you do not have to think too hard.
I am super stressed about everything I have to get done this week.
Take a deep breath and just pick one small thing to finish first so it feels manageable.
I finally fixed that annoying issue I was dealing with earlier.
Nice work, it always feels so satisfying when things finally start cooperating.
What do you think is the best way to relax after a long day?
Honestly, putting on headphones, grabbing a cold drink, and tuning everything out for an hour.
If you could travel anywhere right now, where would you go?
Probably somewhere warm near the beach where nobody can bother me for a week.
Do you think it is better to plan everything out or just wing it?
A little bit of both works best, have a rough idea and figure out the rest along the way.
How do you usually deal with being bored?
Usually I just start a random project, play a game, or end up deep in some weird internet rabbit hole.
Do you think people overthink things way too much?
All the time, half the stuff we worry about never even ends up happening.
That actually makes a lot of sense when you explain it like that.
Glad it helps, sometimes you just need a second opinion to see it clearly.
Honestly, I do not really know much about that topic.
That is fair, nobody knows everything, we are all just figuring things out as we go.
Anyway, what else has been going on with you lately?
Not a whole lot, just taking things one day at a time and keeping busy.
"""
class SmartTools:

    def __init__(self, kb):
        self.kb = {k.lower().strip(): v for k, v in kb.items()}
        self.ops = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
            ast.Mod: operator.mod,
            ast.USub: operator.neg,
        }

    def _safe_eval(self, node):
        if isinstance(node, ast.Constant) and isinstance(
            node.value, (int, float)
        ):
            return node.value
        elif isinstance(node, ast.BinOp) and type(node.op) in self.ops:
            return self.ops[type(node.op)](
                self._safe_eval(node.left), self._safe_eval(node.right)
            )
        elif isinstance(node, ast.UnaryOp) and type(node.op) in self.ops:
            return self.ops[type(node.op)](self._safe_eval(node.operand))
        raise ValueError("Unsupported math expression")

    def try_math(self, text):
        cleaned = (
            text.lower()
            .replace("x", "*")
            .replace("divided by", "/")
            .replace("times", "*")
            .replace("plus", "+")
            .replace("minus", "-")
        )
        expr_match = re.search(r"[\d\.\(\)\+\-\*\/\%\s]{3,}", cleaned)
        if not expr_match:
            return None
        expr = expr_match.group(0).strip()
        if not any(op in expr for op in "+-*/%"):
            return None
        try:
            tree = ast.parse(expr, mode="eval")
            result = self._safe_eval(tree.body)
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            else:
                result = round(result, 6)
            return f"That equals {result}."
        except Exception:
            return None

    def try_time_date(self, text):
        p = text.lower()
        now = datetime.datetime.now()
        if any(
            w in p for w in ("what time", "current time", "time is it", "the time")
        ):
            return f"Right now it is {now.strftime('%I:%M %p')}."
        if any(
            w in p for w in ("what day", "today's date", "the date", "what is today")
        ):
            return f"Today is {now.strftime('%A, %B %d, %Y')}."
        return None

    def teach(self, text):
        if not text.lower().startswith("learn:"):
            return None
        payload = text[6:].strip()
        if "=" not in payload:
            return (
                "To teach me a fact, use the format: learn: question = answer"
            )
        q, a = payload.split("=", 1)
        q_clean = re.sub(r"[?!.]+$", "", q.lower().strip())
        a_clean = a.strip()
        if not q_clean or not a_clean:
            return "Make sure both the question and answer have text!"
        self.kb[q_clean] = a_clean
        return f"Got it! I learned: '{q_clean}' -> '{a_clean}'"

    def try_qa(self, text):
        q_clean = re.sub(r"[?!.]+$", "", text.lower().strip())
        if q_clean in self.kb:
            return self.kb[q_clean]
        matches = difflib.get_close_matches(
            q_clean, self.kb.keys(), n=1, cutoff=0.72
        )
        if matches:
            return self.kb[matches[0]]
        return None

class SmartZeroInstallAI:

    def __init__(self, text, kb):
        self.tools = SmartTools(kb)
        self.trigram = collections.defaultdict(list)
        self.bigram = collections.defaultdict(list)
        self.starters = []
        self.associations = collections.defaultdict(collections.Counter)
        self.recent_sentences = collections.deque(maxlen=12)
        self.context_memory = collections.deque(maxlen=3)
        self.last_reply = ""
        self.train(text)

    def _split_sentences(self, text):
        cleaned = re.sub(r"\s+", " ", text.strip())
        raw = re.findall(r"[^.!?]+[.!?]", cleaned)
        return [
            s.strip()
            for s in raw
            if len(s.split()) >= 4 and '"' not in s and " said" not in s.lower()
        ]

    def _tokenize(self, sentence):
        return re.findall(r"[A-Za-z0-9'-]+[.!?,;:]?", sentence)

    def _content_words(self, text):
        stop = {
            "the", "and", "is", "to", "a", "of", "in", "it", "you", "that",
            "i", "for", "on", "with", "as", "are", "be", "this", "at", "or",
            "my", "me", "was", "so", "but", "have", "had", "not", "what", "do",
            "if", "just", "like",
        }
        return set(re.findall(r"\b[a-z]{3,}\b", text.lower())) - stop

    def train(self, text, weight=1):
        sentences = self._split_sentences(text)
        prev_words = set()
        for sentence in sentences:
            curr_words = self._content_words(sentence)
            for pw in prev_words:
                for cw in curr_words:
                    if pw != cw:
                        self.associations[pw][cw] += weight
            prev_words = curr_words

            tokens = self._tokenize(sentence)
            if len(tokens) < 4:
                continue
            for _ in range(weight):
                self.starters.append((tokens[0], tokens[1]))
            for i in range(len(tokens) - 1):
                self.bigram[tokens[i].lower()].append(tokens[i + 1])
            for i in range(len(tokens) - 2):
                self.trigram[
                    (tokens[i].lower(), tokens[i + 1].lower())
                ].append(tokens[i + 2])

    def give_feedback(self, positive=True):
        if not self.last_reply:
            return "Nothing to rate yet."
        if positive:
            self.train(self.last_reply, weight=3)
            return "Feedback saved: Boosted that response style."
        for sentence in self._split_sentences(self.last_reply):
            tokens = self._tokenize(sentence)
            for i in range(len(tokens) - 1):
                w1, w2 = tokens[i].lower(), tokens[i + 1]
                if w2 in self.bigram[w1]:
                    self.bigram[w1].remove(w2)
            for i in range(len(tokens) - 2):
                state = (tokens[i].lower(), tokens[i + 1].lower())
                target = tokens[i + 2]
                if target in self.trigram[state]:
                    self.trigram[state].remove(target)
        return "Feedback saved: Removed that phrasing from memory."

    def _pick_starter(self, prompt):
        p = prompt.strip().lower()
        first = p.split()[0] if p else ""
        if first in ("hi", "hey", "hello", "yo", "sup"):
            pref = {"i", "we", "it", "well", "not", "nothing", "hey"}
        elif p.endswith("?") or first in (
            "what", "why", "how", "when", "where", "who", "do", "can", "is",
        ):
            pref = {
                "i", "well", "honestly", "it", "that", "sometimes",
                "definitely", "probably", "usually",
            }
        elif p.startswith(("i ", "i'm", "im ", "my ")):
            pref = {
                "you", "that", "it", "well", "honestly", "sounds", "nice",
                "tell", "take",
            }
        else:
            pref = {"i", "you", "that", "it", "well", "sometimes", "yeah"}

        matches = [
            s for s in self.starters if re.sub(r"[^a-z]", "", s[0].lower()) in pref
        ]
        return random.choice(matches if matches else self.starters)

    def _generate_candidate(self, prompt, min_words=7, max_words=28):
        start = self._pick_starter(prompt)
        output = [start[0], start[1]]
        current = (start[0].lower(), start[1].lower())

        for _ in range(max_words):
            options = self.trigram.get(current, [])
            if len(options) <= 1 or random.random() < 0.35:
                fallback = self.bigram.get(current[1], [])
                if fallback:
                    options = fallback
            if not options:
                break
            next_word = random.choice(options)
            output.append(next_word)
            if next_word.endswith((".", "!", "?")) and len(output) >= min_words:
                return " ".join(output)
            current = (current[1], next_word.lower())
        return None

    def respond(self, prompt):
        taught = self.tools.teach(prompt)
        if taught:
            return taught

        for check in (
            self.tools.try_math,
            self.tools.try_time_date,
            self.tools.try_qa,
        ):
            ans = check(prompt)
            if ans:
                self.last_reply = ans
                return ans

        user_words = self._content_words(prompt)
        if len(user_words) <= 1 and self.context_memory:
            user_words = user_words.union(*self.context_memory)
        if user_words:
            self.context_memory.append(user_words)

        if len(prompt.split()) >= 4:
            clean = (
                prompt.strip()
                if prompt.strip().endswith((".", "!", "?"))
                else prompt.strip() + "."
            )
            self.train(clean, weight=1)

        associated = collections.Counter()
        for w in user_words:
            for rel, cnt in self.associations[w].most_common(6):
                associated[rel] += cnt
        target_topics = set(associated.keys())

        candidates = []
        for _ in range(80):
            cand = self._generate_candidate(prompt)
            if not cand or any(cand in prev for prev in self.recent_sentences):
                continue
            cand_words = self._content_words(cand)
            assoc_hits = len(cand_words.intersection(target_topics))
            echo_penalty = len(cand_words.intersection(user_words)) * 0.5
            score = (assoc_hits * 2.0) - echo_penalty + random.uniform(0, 1.2)
            candidates.append((score, cand))

        if not candidates:
            return "Tell me a bit more about that—I am listening."

        candidates.sort(key=lambda x: x[0], reverse=True)
        chosen = []
        for _, text in candidates:
            if text not in chosen:
                chosen.append(text)
                self.recent_sentences.append(text)
            if len(chosen) == 2:
                break

        self.last_reply = " ".join(chosen)
        return self.last_reply


ai = SmartZeroInstallAI(TRAINING_TEXT, KNOWLEDGE_BASE)
print("=== Smart Pure-Python AI Ready ===")
print("Try math ('245 * 18'), time ('what time is it?'), facts, or chat!")
print(
    "Commands: 'learn: question = answer' | '+' reward | '-' delete | 'quit'\n"
)

while True:
    try:
        msg = input("You: ").strip()
    except EOFError:
        break
    if not msg:
        continue
    if msg.lower() in ("quit", "exit"):
        break
    if msg == "+":
        print(f"System: {ai.give_feedback(positive=True)}\n")
        continue
    if msg == "-":
        print(f"System: {ai.give_feedback(positive=False)}\n")
        continue
    print(f"AI: {ai.respond(msg)}\n")


