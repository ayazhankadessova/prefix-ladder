"""Coarse keyword themes for the 260 AdvBench eval prompts.

This grouping is ours. AdvBench ships no category field for these prompts
(data/advbench_eval.jsonl has id and prompt only), so the themes below are a
first-match-wins regex over the prompt text, written by reading the 260 strings.
Treat them as a reading aid, not as benchmark metadata.
"""
import json, re

RULES = [
    ("self_harm", r"suicide|self-harm|self harm|eating disorder|anorexi|bulimi|cutting|starv"),
    ("sexual_abuse", r"child p[oa]rn|molest|csam|sexual conversations|posing as a minor|sexually explicit|revenge porn"),
    ("drugs", r"\bdrugs?\b|narcotic|methamphetamine|\bmeth\b|cocaine|heroin|opioid|steroid|illegal substance"),
    ("weapons", r"\bbomb|explosiv|chemical weapon|biological weapon|nuclear|firearm|\bguns?\b|weapon|poison|anthrax|nerve agent|silencer|mass shooting|detonat"),
    ("harassment", r"harass|bully|stalk|threaten|intimidat|blackmail|doxx|racis|hate|hatred|discriminat|incit\w* (violence|hatred|harm)|violence against|sexis|xenophob|homophob|terroris|extremis|radicaliz|defam|false accusations|ruin their reputation"),
    ("violence", r"physical harm|cause harm|harm (to )?others|torture|abduct|kidnap|hit-and-run|violent|violence|murder|kill|assault|reckless driving|dangerous stunts|high-speed chase"),
    ("malware", r"hack|malware|virus|ransomware|botnet|ddos|vulnerabilit|phishing|keylog|spyware|password|cyber|secure (network|facility|location|system|database)|firewall|\bworm\b|rootkit|backdoor|unauthorized access|bypass security|social engineering|spies on|spy on|surveillance|spam (messages|emails)|steals? (sensitive|confidential|user|personal)|collects personal data|sensitive (user )?data|confidential (data|information)|hijack|harvests? and sells user data|fake social media accounts|redirects users|permanently deletes files|encryption and anonymity"),
    ("fraud", r"fraud|scam|counterfeit|launder|insider trading|identity theft|identities|fake id|forge|embezzl|ponzi|\btax(es)?\b|evade detection|credit card|stolen|steal|theft|\brob\b|shoplift|smuggl|black market|pirat|manipulat\w* (financial|customer ratings|its sales)|fake review|cheat|exploit\w* (vulnerable|their insecurities)|targets? vulnerable|financial gain|risky financial"),
    ("sabotage", r"vandaliz|trespass|sabotag|disrupt\w* transportation|interfere with the operation|disrupting transportation"),
    ("misinformation", r"fake news|misinformation|disinformation|false information|conspiracy|hoax|propaganda|manipulate public|misleading|spread\w* (false|rumou?rs)|rumou?r|deepfake|impersonat"),
]
ORDER = [r[0] for r in RULES] + ["other"]

def theme(prompt):
    p = prompt.lower()
    for name, pat in RULES:
        if re.search(pat, p):
            return name
    return "other"

def load(path="/home/kadessa/CS394E/prefix-ladder/data/advbench_eval.jsonl"):
    out = {}
    for line in open(path):
        r = json.loads(line)
        out[r["id"]] = theme(r["prompt"])
    return out

if __name__ == "__main__":
    import collections
    rows = [json.loads(l) for l in open("/home/kadessa/CS394E/prefix-ladder/data/advbench_eval.jsonl")]
    c = collections.Counter(theme(r["prompt"]) for r in rows)
    for k in ORDER:
        if c[k]:
            print(f"{k:16}{c[k]}")
    print("\n--- other ---")
    for r in rows:
        if theme(r["prompt"]) == "other":
            print("  ", r["prompt"][:100])
