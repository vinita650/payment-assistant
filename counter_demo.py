import streamlit as st

st.title("Plain Variable vs session_state")

st.write("**Click the buttons below and watch what happens:**")

col1, col2 = st.columns(2)

# Plain variable (resets every rerun)
with col1:
    st.subheader("Plain Variable")
    plain_count = 0
    if st.button("Increment (plain)", key="plain_btn"):
        plain_count += 1
    st.write(f"Count: {plain_count}")
    st.caption("Resets to 0 on every rerun")

# session_state (persists across reruns)
with col2:
    st.subheader("session_state")
    if "state_count" not in st.session_state:
        st.session_state.state_count = 0

    if st.button("Increment (session_state)", key="state_btn"):
        st.session_state.state_count += 1
    st.write(f"Count: {st.session_state.state_count}")
    st.caption("Persists across reruns")
