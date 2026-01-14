import streamlit as st
from math import ceil, log2

st.set_page_config(page_title="Personal Rank Builder", layout="centered")


# -----------------------------
# Helpers
# -----------------------------
def estimated_questions(n: int) -> int:
    if n <= 1:
        return 0
    return n * ceil(log2(n))


def pair_key(a: str, b: str) -> tuple[str, str]:
    return (a, b) if a < b else (b, a)


def cache_get(cache: dict, a: str, b: str) -> str | None:
    return cache.get(pair_key(a, b))


def cache_set(cache: dict, a: str, b: str, winner: str) -> None:
    cache[pair_key(a, b)] = winner


def reset_all():
    st.session_state.page = "input"
    st.session_state.options = []
    st.session_state.compare_cache = {}
    st.session_state.ranked = []
    st.session_state.remaining = []
    st.session_state.current_item = None
    st.session_state.lo = 0
    st.session_state.hi = 0
    st.session_state.mid = 0


# -----------------------------
# Session state init
# -----------------------------
if "page" not in st.session_state:
    st.session_state.page = "input"  # input | compare | results

if "options" not in st.session_state:
    st.session_state.options = []

if "compare_cache" not in st.session_state:
    st.session_state.compare_cache = {}

# Binary-insertion ranking state
if "ranked" not in st.session_state:
    st.session_state.ranked = []

if "remaining" not in st.session_state:
    st.session_state.remaining = []

if "current_item" not in st.session_state:
    st.session_state.current_item = None

if "lo" not in st.session_state:
    st.session_state.lo = 0

if "hi" not in st.session_state:
    st.session_state.hi = 0

if "mid" not in st.session_state:
    st.session_state.mid = 0


# -----------------------------
# Page 1: input options
# -----------------------------
if st.session_state.page == "input":
    st.title("Personal rank Builder")
    st.caption("Type options, press Enter to add. Remove options by clicking 'x'. Then click Start.")

    def add_option():
        raw = st.session_state.new_option.strip()
        if not raw:
            return
        if raw in st.session_state.options:
            st.session_state.new_option = ""
            return
        st.session_state.options.append(raw)
        st.session_state.new_option = ""

    st.text_input(
        "Input text here",
        key="new_option",
        on_change=add_option,
        placeholder="e.g., movies, books, vacation spots...",
    )

    # Tag-like rows with delete buttons
    if st.session_state.options:
        st.write("")
        for idx, opt in enumerate(st.session_state.options):
            c1, c2 = st.columns([8, 1])
            with c1:
                st.markdown(
                    f"""
                    <div style="
                        padding: 10px 12px;
                        background: #777;
                        color: white;
                        border-radius: 4px;
                        font-weight: 600;
                    ">
                        {opt}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with c2:
                if st.button("✕", key=f"del_{idx}", use_container_width=True):
                    st.session_state.options.pop(idx)
                    st.rerun()

    st.divider()

    n = len(st.session_state.options)
    if n >= 2:
        st.caption(f"{n} options • expected questions ≈ {estimated_questions(n)} (worst-case)")
        if st.button("Start", type="primary", use_container_width=True):
            # Initialize binary insertion run
            st.session_state.compare_cache = {}
            st.session_state.ranked = [st.session_state.options[0]]
            st.session_state.remaining = st.session_state.options[1:].copy()

            st.session_state.current_item = None
            st.session_state.lo = 0
            st.session_state.hi = len(st.session_state.ranked)

            st.session_state.page = "compare"
            st.rerun()
    else:
        st.info("Add at least 2 options to start.")

    st.write("")
    if st.button("Reset", use_container_width=True):
        reset_all()
        st.rerun()


# -----------------------------
# Page 2: comparisons (binary insertion)
# -----------------------------
elif st.session_state.page == "compare":
    st.title("Which do you prefer?")

    ranked = st.session_state.ranked
    cache = st.session_state.compare_cache

    # If no current item, pull next from remaining
    if st.session_state.current_item is None:
        if not st.session_state.remaining:
            st.session_state.page = "results"
            st.rerun()

        st.session_state.current_item = st.session_state.remaining.pop(0)
        st.session_state.lo = 0
        st.session_state.hi = len(ranked)

    x = st.session_state.current_item

    # If ranked list empty (shouldn't happen), just add
    if not ranked:
        ranked.append(x)
        st.session_state.current_item = None
        st.rerun()

    # If bounds converged, insert and move on
    if st.session_state.lo >= st.session_state.hi:
        ranked.insert(st.session_state.lo, x)
        st.session_state.current_item = None
        st.rerun()

    # Otherwise compare against the midpoint
    st.session_state.mid = (st.session_state.lo + st.session_state.hi) // 2
    pivot = ranked[st.session_state.mid]

    # Check cache first
    cached = cache_get(cache, x, pivot)
    if cached is not None:
        # winner = x means x should come BEFORE pivot
        if cached == x:
            st.session_state.hi = st.session_state.mid
        else:
            st.session_state.lo = st.session_state.mid + 1
        st.rerun()

    colA, colMid, colB = st.columns([4, 1, 4])

    with colA:
        if st.button(x, use_container_width=True):
            cache_set(cache, x, pivot, x)
            st.session_state.hi = st.session_state.mid
            st.rerun()

    with colMid:
        st.markdown(
            "<div style='text-align:center; font-weight:800; padding-top: 0.75rem;'>VS</div>",
            unsafe_allow_html=True,
        )

    with colB:
        if st.button(pivot, use_container_width=True):
            cache_set(cache, x, pivot, pivot)
            st.session_state.lo = st.session_state.mid + 1
            st.rerun()

    st.divider()
    st.caption(f"Answered comparisons: {len(cache)}")
    # st.caption(f"Inserting: **{x}** into ranking of {len(ranked)} items")

    # (Optional) show current partial ranking
    # with st.expander("Show current partial ranking"):
    #     for i, item in enumerate(ranked, start=1):
    #         st.write(f"{i}. {item}")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Restart list", use_container_width=True):
            reset_all()
            st.rerun()
    with c2:
        if st.button("Back to input (keeps list)", use_container_width=True):
            st.session_state.compare_cache = {}
            st.session_state.ranked = []
            st.session_state.remaining = []
            st.session_state.current_item = None
            st.session_state.page = "input"
            st.rerun()


# -----------------------------
# Page 3: results
# -----------------------------
elif st.session_state.page == "results":
    st.title("Your ranking")

    final = st.session_state.ranked

    for i, item in enumerate(final, start=1):
        st.markdown(f"### {i}. {item}")

    st.divider()

    # --- ONLY shown on final ranking page ---
    num_questions = len(st.session_state.compare_cache)
    st.caption(f"Questions answered: {num_questions}")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Rank another list", type="primary", use_container_width=True):
            reset_all()
            st.rerun()
    with c2:
        if st.button("Back to input (keep list)", use_container_width=True):
            st.session_state.page = "input"
            st.rerun()