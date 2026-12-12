import streamlit as st
import startup_advisor as sa  # Aapki original file import ho rahi hai

# Page configuration
st.set_page_config(
    page_title="Startup Idea Advisor",
    page_icon="🚀",
    layout="centered"
)

# Custom styling for clean cards & badges
st.markdown("""
    <style>
    .idea-card {
        padding: 1.2rem;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        background-color: #f9fafb;
        margin-bottom: 1rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------
# SESSION STATE INITIALIZATION
# ------------------------------------------------------------------
if "answers" not in st.session_state:
    st.session_state.answers = {}      # User ke yes/no answers
if "show_why" not in st.session_state:
    st.session_state.show_why = False  # WHY explanation toggle


class AskUser(Exception):
    """Custom exception taaki generator expression ke andar RuntimeError na aaye."""
    pass


def run_inference_step(answers):
    """
    Aapke original RULES, QUESTIONS aur GOALS ka use karke
    backward chaining simulate karta hai.
    """
    proved = {}
    how = {}
    stack = []

    def prove(goal):
        if goal in sa.QUESTIONS:
            if goal in answers:
                return answers[goal]
            # StopIteration ki jagah AskUser raise karenge
            raise AskUser(goal, list(stack))

        if goal in proved:
            return proved[goal]

        for rid, concl, conds in sa.RULES:
            if concl != goal:
                continue
            stack.append((goal, rid, conds))
            try:
                ok = all(prove(c) for c in conds)
            finally:
                stack.pop()

            if ok:
                proved[goal] = True
                how[goal] = (rid, conds)
                return True

        proved[goal] = False
        return False

    try:
        for goal in sa.GOALS:
            prove(goal)
        found = [g for g in sa.GOALS if proved.get(g)]
        return "DONE", found, how, None
    except AskUser as e:
        next_fact, current_stack = e.args
        return "ASK", next_fact, how, current_stack
    
def get_why_lines(fact, stack):
    """Aapke Engine.explain_why() jaisa exact explanation list banata hai."""
    lines = []
    goal, rid, conds = stack[-1]
    lines.append(
        f"I am asking about **'{sa.label(fact)}'** because it is a condition of "
        f"rule **`{rid}`**: `IF {' AND '.join(conds)} THEN {goal}`"
    )
    for g, r, _ in reversed(stack[:-1]):
        lines.append(f"↳ And **`{goal}`** is needed to prove **`{g}`** (rule `{r}`).")
        goal = g
    lines.append(f"🎯 So I am trying to find out if **'{sa.label(goal)}'** suits you.")
    return lines


def render_how_tree(goal, how, depth=0):
    """Aapke Engine.explain_how() jaisa recursive proof tree Streamlit par render karta hai."""
    indent = "&nbsp;" * (depth * 6)
    rid, conds = how[goal]
    st.markdown(f"{indent}🔹 **rule `{rid}`**: `IF {' AND '.join(conds)} THEN {goal}`", unsafe_allow_html=True)
    for c in conds:
        if c in sa.QUESTIONS:
            st.markdown(f"{indent}&nbsp;&nbsp;&nbsp;&nbsp;✅ `{c}`: you answered **YES**", unsafe_allow_html=True)
        else:
            render_how_tree(c, how, depth + 1)


def reset_advisor():
    st.session_state.answers = {}
    st.session_state.show_why = False


# ------------------------------------------------------------------
# HEADER & SIDEBAR
# ------------------------------------------------------------------
st.title("🚀 Startup Idea Advisor")
st.caption("Knowledge-Based Expert System (Backward Chaining) • BCA-303P AI Lab")

with st.sidebar:
    st.header("📊 Session Status")
    st.metric("Questions Answered", len(st.session_state.answers))
    if st.button("🔄 Restart Advisor"):
        reset_advisor()
        st.rerun()

    if st.session_state.answers:
        st.divider()
        st.subheader("Your Answers")
        for f, ans in st.session_state.answers.items():
            icon = "✅ Yes" if ans else "❌ No"
            st.write(f"**{sa.label(f).capitalize()}**: {icon}")

# ------------------------------------------------------------------
# MAIN EXECUTION FLOW
# ------------------------------------------------------------------
status, data, how_tree, current_stack = run_inference_step(st.session_state.answers)

if status == "ASK":
    fact = data
    q_num = len(st.session_state.answers) + 1

    st.subheader(f"Question {q_num}")
    st.info(f"### {sa.QUESTIONS[fact]}")

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("✅ Yes", type="primary"):
            st.session_state.answers[fact] = True
            st.session_state.show_why = False
            st.rerun()
    with col2:
        if st.button("❌ No"):
            st.session_state.answers[fact] = False
            st.session_state.show_why = False
            st.rerun()
    with col3:
        if st.button("❓ Why?"):
            st.session_state.show_why = not st.session_state.show_why

    # WHY Explanation Box
    if st.session_state.show_why and current_stack:
        with st.expander("🔍 WHY is this question being asked?", expanded=True):
            for line in get_why_lines(fact, current_stack):
                st.markdown(line)

elif status == "DONE":
    found = data
    st.success(f"Analysis Complete! Questions asked: **{len(st.session_state.answers)}** | Rules fired: **{len(how_tree)}**")

    if not found:
        st.warning("### No strong startup idea matches your answers yet.")
        st.write(
            "**ADVICE:** Start part-time, learn one skill (coding, sales or content), "
            "build a small network and run this advisor again."
        )
    else:
        st.subheader(f"🎯 {len(found)} Startup Idea(s) Suit You")
        for idx, g in enumerate(found, 1):
            title, capital, revenue, risk, advice = sa.IDEAS[g]
            with st.container(border=True):
                st.markdown(f"### {idx}. {title}")
                c1, c2, c3 = st.columns(3)
                c1.metric("💰 Capital Needed", capital)
                c2.metric("⏱️ First Revenue", revenue)
                c3.metric("⚠️ Risk Level", risk)
                st.markdown(f"**💡 First Step Advice:** {advice}")

                # HOW Explanation Expander
                with st.expander(f"🧠 See HOW '{title}' was concluded"):
                    render_how_tree(g, how_tree)

    st.divider()
    st.caption(
        "Note: General guidance only, not financial or legal advice. "
        "Please talk to a mentor or chartered accountant before investing."
    )
    if st.button("🔄 Start Over", type="primary"):
        reset_advisor()
        st.rerun()