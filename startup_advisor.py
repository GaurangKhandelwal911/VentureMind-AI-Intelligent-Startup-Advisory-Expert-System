"""
Startup Idea Advisor - Knowledge-Based Expert System
Course  : Artificial Intelligence Lab (BCA-303P), BCA 5th semester
Language: Python 3 (no expert-system library used; everything is written by us)

Structure of this file
  PART 1  Knowledge base  - askable facts (QUESTIONS) + idea profiles (IDEAS)
  PART 2  Rule base       - IF-THEN rules (RULES), some of them chained
  PART 3  Inference engine- backward chaining (class Engine)
  PART 4  Explanation     - WHY (while asking) and HOW (after the result)
  PART 5  User interface  - yes/no console questions, result with advice,
          and a small menu to ask HOW for any result

Run:  python startup_advisor.py
Answer each question with  yes / no / why / quit  (y and n also work).
"""

import sys
import textwrap

# ======================================================================
# PART 1 : KNOWLEDGE BASE
# ======================================================================

# 1a. Askable facts (18).  fact_name -> question shown to the user.
QUESTIONS = {
    "tech_skills":        "Can you code or build software/apps yourself?",
    "has_tech_cofounder": "Do you have a co-founder or friend who can build the tech for you?",
    "budget_low":         "Will you have to start with a small budget (under Rs. 5 lakh)?",
    "budget_high":        "Can you arrange Rs. 25 lakh or more (savings, angel investor or grant)?",
    "wants_fast_revenue": "Do you want to earn money within the first 3 to 6 months?",
    "wants_scale":        "Do you dream of serving lakhs of customers across India or abroad?",
    "full_time":          "Can you work on the startup full time (not alongside a job or studies)?",
    "risk_tolerant":      "Are you comfortable with the risk of losing money and having no salary?",
    "likes_selling":      "Do you enjoy talking to customers and selling?",
    "has_network":        "Do you have contacts in industry, colleges or villages who could become customers?",
    "wants_social_impact":"Do you want your startup to solve a social problem?",
    "passion_education":  "Are you passionate about education or teaching?",
    "passion_health":     "Are you passionate about health and fitness?",
    "passion_food":       "Are you passionate about food and cooking?",
    "passion_finance":    "Are you interested in money, banking or investing?",
    "passion_agri":       "Are you interested in farming or rural India?",
    "urban_market":       "Do you live in or near a big city where many young customers are available?",
    "content_skills":     "Can you make videos, write, or design content regularly?",
}

# 1b. Names of facts that are derived by rules (shown in HOW / WHY).
DERIVED_LABELS = {
    "can_build_product": "you can get a product built",
    "low_capital_model": "a low-capital, quick-revenue model suits you",
    "scalable_model":    "a scalable product business suits you",
    "founder_ready":     "you are ready to be a full-time founder",
    "strong_sales":      "you have strong sales ability",
    "funded_path":       "you can follow a funded (investor-backed) path",
    "impact_driven":     "you are an impact-driven founder",
}

# 1c. Idea profiles (12).  idea -> (title, capital needed, time to first
#     revenue, risk level, first step advice)
IDEAS = {
    "edtech_platform":  ("EdTech Platform (online learning app)", "Rs. 5-15 lakh", "9-12 months", "Medium",
                         "Pick one exam or skill, build a simple MVP and test it with 50 students."),
    "tutoring_business":("Online Tutoring / Coaching Service", "Under Rs. 1 lakh", "1-2 months", "Low",
                         "Start with 5 students on Zoom or Google Meet, then add teachers."),
    "healthtech_app":   ("HealthTech / Fitness App", "Rs. 10-25 lakh", "9-15 months", "High",
                         "Focus on one problem (diet, yoga, sleep) and talk to 20 users first. "
                         "Always add a doctor consultation disclaimer."),
    "home_food_brand":  ("Home-Kitchen Food Brand", "Under Rs. 2 lakh", "1-2 months", "Low",
                         "Sell 2-3 signature items on Swiggy/Zomato or WhatsApp and get FSSAI registration."),
    "cloud_kitchen":    ("Cloud Kitchen", "Rs. 10-20 lakh", "3-5 months", "Medium",
                         "Rent a small kitchen, list on delivery apps and track repeat orders daily."),
    "fintech_product":  ("FinTech Product (payments / investing tool)", "Rs. 15-30 lakh", "12-18 months", "High",
                         "Study RBI/SEBI rules first and partner with a licensed bank or NBFC."),
    "agritech_venture": ("AgriTech Venture", "Rs. 5-15 lakh", "6-12 months", "Medium",
                         "Work with one village cluster, solve one pain (price, storage, advice) and expand."),
    "b2b_saas":         ("B2B SaaS Product", "Rs. 10-25 lakh", "6-12 months", "Medium",
                         "Find 5 small businesses with one repeated problem and build a tool just for them."),
    "digital_agency":   ("Digital / Web Development Agency", "Under Rs. 2 lakh", "1-3 months", "Low",
                         "Build a portfolio of 3 projects and approach local businesses for websites."),
    "content_business": ("Content Creator Business", "Under Rs. 1 lakh", "4-8 months", "Low",
                         "Choose one niche, post consistently for 90 days, then add sponsors and courses."),
    "ecommerce_brand":  ("Niche E-commerce Brand", "Rs. 3-8 lakh", "2-4 months", "Medium",
                         "Test 3 products with small ad spends before buying stock in bulk."),
    "hardware_startup": ("Hardware / IoT Startup", "Rs. 25-50 lakh", "18-24 months", "High",
                         "Build a prototype, test with 10 pilot customers and apply for startup grants."),
    "social_enterprise":("Social Enterprise", "Rs. 2-8 lakh", "6-9 months", "Medium",
                         "Define the problem with the affected community and test a paid pilot."),
}

# ======================================================================
# PART 2 : RULE BASE      rule = (id, conclusion, [conditions])
#   All conditions of a rule must be true (AND).  Two rules with the same
#   conclusion work as OR.  A condition can be an askable fact OR the
#   conclusion of another rule - that is how rules are chained.
# ======================================================================
RULES = [
    # ---- Level 1 : rules that use only user answers -------------------
    ("r1",  "can_build_product", ["tech_skills"]),
    ("r2",  "can_build_product", ["has_tech_cofounder"]),
    ("r3",  "low_capital_model", ["budget_low", "wants_fast_revenue"]),
    ("r4",  "founder_ready",     ["full_time", "risk_tolerant"]),
    ("r5",  "strong_sales",      ["likes_selling", "has_network"]),
    ("r6",  "impact_driven",     ["wants_social_impact", "has_network"]),
    # ---- Level 2 : rules that use level-1 results (chaining) ----------
    ("r7",  "scalable_model",    ["can_build_product", "wants_scale"]),
    ("r8",  "funded_path",       ["budget_high", "founder_ready"]),
    # ---- Level 3 : final recommendations ------------------------------
    ("r9",  "edtech_platform",   ["passion_education", "scalable_model"]),
    ("r10", "tutoring_business", ["passion_education", "low_capital_model"]),
    ("r11", "healthtech_app",    ["passion_health", "scalable_model", "founder_ready"]),
    ("r12", "home_food_brand",   ["passion_food", "low_capital_model"]),
    ("r13", "cloud_kitchen",     ["passion_food", "funded_path", "urban_market"]),
    ("r14", "fintech_product",   ["passion_finance", "scalable_model", "founder_ready"]),
    ("r15", "agritech_venture",  ["passion_agri", "impact_driven"]),
    ("r16", "b2b_saas",          ["scalable_model", "strong_sales"]),
    ("r17", "digital_agency",    ["can_build_product", "strong_sales", "low_capital_model"]),
    ("r18", "content_business",  ["content_skills", "low_capital_model"]),
    ("r19", "ecommerce_brand",   ["likes_selling", "urban_market", "low_capital_model"]),
    ("r20", "hardware_startup",  ["scalable_model", "funded_path"]),
    ("r21", "social_enterprise", ["impact_driven", "low_capital_model"]),
]

GOALS = list(IDEAS.keys())          # the engine tries to prove each of these


def label(fact):
    """Readable text for any fact name."""
    if fact in QUESTIONS:
        return fact.replace("_", " ")
    return DERIVED_LABELS.get(fact, IDEAS[fact][0] if fact in IDEAS else fact)


# ======================================================================
# PART 3 : INFERENCE ENGINE  (backward chaining)
# ======================================================================
class Engine:
    def __init__(self):
        self.answers = {}   # askable fact -> True / False  (each asked only once)
        self.proved = {}    # derived fact -> True / False  (memory of results)
        self.how = {}       # derived fact -> (rule id, conditions) that proved it
        self.stack = []     # goals being proved now: (goal, rule id, conditions)
        self.q_count = 0

    # prove(goal): is the goal true?  Backward chaining = start from the goal
    # and look for rules that conclude it; then prove each condition.
    def prove(self, goal):
        if goal in QUESTIONS:                       # base fact -> ask user
            return self.ask(goal)
        if goal in self.proved:                     # already worked out
            return self.proved[goal]
        for rid, concl, conds in RULES:             # try every rule for this goal
            if concl != goal:
                continue
            self.stack.append((goal, rid, conds))
            ok = all(self.prove(c) for c in conds)  # stops at first false condition
            self.stack.pop()
            if ok:
                self.proved[goal] = True
                self.how[goal] = (rid, conds)       # remember for HOW
                return True
        self.proved[goal] = False
        return False

    # ------------------------------------------------------------------
    # PART 5 (UI) : ask one yes/no question; supports WHY
    # ------------------------------------------------------------------
    def ask(self, fact):
        if fact in self.answers:
            return self.answers[fact]
        self.q_count += 1
        prompt = f"Q{self.q_count}. {QUESTIONS[fact]} (yes/no/why): "
        while True:
            reply = input(prompt).strip().lower()
            if not sys.stdin.isatty():              # echo answer when input is piped
                print(reply)
            if reply in ("yes", "y"):
                self.answers[fact] = True
                return True
            if reply in ("no", "n"):
                self.answers[fact] = False
                return False
            if reply == "why":
                self.explain_why(fact)
            elif reply in ("quit", "exit", "q"):
                print("Goodbye!")
                sys.exit(0)
            else:
                print("  Please type yes, no, why or quit.")
            prompt = "     Your answer (yes/no/why): "

    # ------------------------------------------------------------------
    # PART 4 : EXPLANATION
    # ------------------------------------------------------------------
    def explain_why(self, fact):
        """WHY: show the rule being tested and the chain of goals above it."""
        goal, rid, conds = self.stack[-1]
        print(f"  WHY: I am asking about '{label(fact)}' because it is a condition")
        print(f"       of rule {rid}:  IF {' AND '.join(conds)}  THEN {goal}")
        for g, r, _ in reversed(self.stack[:-1]):
            print(f"       and '{goal}' is needed to prove '{g}' (rule {r}).")
            goal = g
        print(f"       So I am trying to find out if '{label(goal)}' suits you.")

    def explain_how(self, goal, depth=1):
        """HOW: print the proof tree of a conclusion."""
        pad = "   " * depth
        rid, conds = self.how[goal]
        print(f"{pad}rule {rid}: IF {' AND '.join(conds)} THEN {goal}")
        for c in conds:
            if c in QUESTIONS:
                print(f"{pad}   - {c}: you answered YES")
            else:
                self.explain_how(c, depth + 1)


# ======================================================================
# PART 5 : USER INTERFACE
# ======================================================================
def banner():
    print("=" * 62)
    print("        STARTUP IDEA ADVISOR  -  Expert System")
    print("=" * 62)
    print("Answer yes or no. Type 'why' to see why a question is asked.")
    print()


def show_result(engine):
    found = [g for g in GOALS if engine.proved.get(g)]
    print()
    print("=" * 62)
    if not found:
        print("RESULT: No strong startup idea matches your answers yet.")
        print(textwrap.fill("ADVICE: Start part-time, learn one skill (coding, sales or "
                            "content), build a small network and run this advisor again.",
                            width=70, subsequent_indent="        "))
    else:
        print(f"RESULT: {len(found)} startup idea(s) suit you")
        for n, g in enumerate(found, 1):
            title, capital, revenue, risk, advice = IDEAS[g]
            print()
            print(f"{n}. {title}")
            print(f"   Capital: {capital} | First revenue: {revenue} | Risk: {risk}")
            print(textwrap.fill("ADVICE: " + advice, width=70,
                                initial_indent="   ", subsequent_indent="           "))
    print("=" * 62)
    print(f"Questions asked: {engine.q_count}   Rules fired: {len(engine.how)}")
    print("Note: general guidance only, not financial or legal advice.")
    print("      Please talk to a mentor or chartered accountant before investing.")
    return found


def how_menu(engine, found):
    """HOW: user picks a result and sees which rules produced it."""
    while found:
        reply = input("\nEnter an idea number to see HOW it was concluded (Enter to exit): ").strip()
        if not sys.stdin.isatty():
            print(reply)
        if not reply:
            break
        if reply.isdigit() and 1 <= int(reply) <= len(found):
            g = found[int(reply) - 1]
            print(f"HOW: '{IDEAS[g][0]}' was concluded like this:")
            engine.explain_how(g)
        else:
            print("  Please type a number from the list.")
    print("Thank you for using Startup Idea Advisor. Good luck!")


def main():
    banner()
    engine = Engine()
    for goal in GOALS:          # backward chaining: try each idea as a goal
        engine.prove(goal)
    found = show_result(engine)
    how_menu(engine, found)


if __name__ == "__main__":
    main()
