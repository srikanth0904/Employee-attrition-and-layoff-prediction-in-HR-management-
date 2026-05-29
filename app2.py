import streamlit as st
import pandas as pd
import os
import matplotlib.pyplot as plt  


st.set_page_config(page_title="Employee Analytics System", layout="wide")

# STYLE
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
    color: white;
}
.block-container {
    background: rgba(255, 255, 255, 0.05);
    padding: 2rem;
    border-radius: 15px;
}
</style>
""", unsafe_allow_html=True)
# 

USER_FILE = "users.csv"

# ---------- USER FILE ----------
if not os.path.exists(USER_FILE):
    pd.DataFrame(columns=["username","password","role"]).to_csv(USER_FILE,index=False)
else:
    users = pd.read_csv(USER_FILE)
    if "role" not in users.columns:
        users["role"] = "Employee"
        users.to_csv(USER_FILE, index=False)

# ---------- SIGNUP ----------
def signup():
    st.subheader("Create Account")
    new_user = st.text_input("Create Username")
    new_password = st.text_input("Create Password", type="password")
    role = st.selectbox("Select Role", ["Employee", "HR"])

    if st.button("Sign Up"):
        users = pd.read_csv(USER_FILE)
        if new_user in users["username"].values:
            st.warning("Username already exists")
        else:
            new_data = pd.DataFrame({
                "username":[new_user],
                "password":[new_password],
                "role":[role]
            })
            users = pd.concat([users, new_data], ignore_index=True)
            users.to_csv(USER_FILE, index=False)
            st.success("Account created successfully!")

# ---------- LOGIN ----------
def login():
    st.subheader("Login Portal")

    tab1, tab2, tab3 = st.tabs([ "HR Login","Employee Login", "Guest Login"])

    # HR
    with tab1:
        u = st.text_input("Username", key="hr")
        p = st.text_input("Password", type="password", key="hr_p")
        if st.button("Login HR"):
            users = pd.read_csv(USER_FILE)
            user = users[(users["username"]==u)&(users["password"]==p)]
            if not user.empty and user.iloc[0]["role"]=="HR":
                st.session_state["logged_in"]=True
                st.session_state["role"]="HR"
                st.rerun()
            else:
                st.error("Invalid")
    # EMPLOYEE
    with tab2:
        u = st.text_input("Username", key="emp")
        p = st.text_input("Password", type="password", key="emp_p")
        if st.button("Login Employee"):
            users = pd.read_csv(USER_FILE)
            user = users[(users["username"]==u)&(users["password"]==p)]
            if not user.empty and user.iloc[0]["role"]=="Employee":
                st.session_state["logged_in"]=True
                st.session_state["role"]="Employee"
                st.rerun()
            else:
                st.error("Invalid")

    # GUEST
    with tab3:
        name = st.text_input("Enter Name")
        if st.button("Enter Guest"):
            st.session_state["logged_in"]=True
            st.session_state["role"]="Guest"
            st.session_state["guest_name"]=name
            st.rerun()

# ---------- MAIN ----------
def main_app():
    st.markdown("""
    <h1 style='text-align:center; color:#00ffd5;'>
    Explainable Machine Learning Framework for Predicting Employee Attrition and Layoffs in HR Management
    </h1>
    """, unsafe_allow_html=True)

    st.markdown("""
    <p style='text-align:center; color:#ffcc70;'>
     Don’t wait for risk — predict it, prevent it, grow from it.
    </p>
    """, unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    role = st.session_state.get("role")

    if role == "HR":
        menu = st.sidebar.selectbox("Navigation",
            ["Attrition Dashboard","Layoff Prediction","Logout"])
    elif role == "Guest":
        menu = st.sidebar.selectbox("Navigation",
            ["Guest Dashboard","Logout"])
    else:
        menu = st.sidebar.selectbox("Navigation",
            ["Layoff Prediction","Logout"])

    if menu == "Logout":
        st.session_state["logged_in"]=False
        st.rerun()

          # ================= ATTRITION ================= #
    if menu == "Attrition Dashboard":

        st.title(" Employee Attrition Dashboard")

        file = st.file_uploader("Upload Dataset", type=["csv","xlsx"], key="attrition")

        if file:

            df = pd.read_csv(file) if file.name.endswith(".csv") else pd.read_excel(file)

            if df["Attrition"].dtype == "object":
                attrition_df = df[df["Attrition"] == "Yes"]
            else:
                attrition_df = df[df["Attrition"] == 1]

            #  UPDATED LOGIC (MULTIPLE REASONS)
            def get_reason(row):
                reasons = []

                if row.get("MonthlyIncome", 0) < 30000:
                    reasons.append("Low Salary")

                if row.get("WorkLifeBalance", 3) < 2:
                    reasons.append("Poor Work-Life Balance")

                if row.get("JobSatisfaction", 3) < 2:
                    reasons.append("Low Job Satisfaction")

                if row.get("PerformanceRating", 3) < 2:
                    reasons.append("Low Performance")

                if not reasons:
                    return "Career Growth / Better Opportunity"

                return ", ".join(reasons)

            attrition_df = attrition_df.copy()
            attrition_df["Reason"] = attrition_df.apply(get_reason, axis=1)

            col1, col2 = st.columns(2)
            col1.metric("Total Employees", len(df))
            col2.metric("Attrition Count", len(attrition_df))

            if "Department" in df.columns:
                dept = st.selectbox(
                    "Filter by Department",
                    ["All"] + list(df["Department"].dropna().unique())
                )
                if dept != "All":
                    attrition_df = attrition_df[attrition_df["Department"] == dept]

            st.subheader(" Employees Who Left (With Reasons)")
            st.dataframe(attrition_df)

            if "Department" in attrition_df.columns:
                st.subheader(" Department-wise Attrition Count")

                dept_count = attrition_df["Department"].value_counts().reset_index()
                dept_count.columns = ["Department","Count"]

                st.dataframe(dept_count)
                st.bar_chart(dept_count.set_index("Department"))

            st.subheader(" Attrition Reason Analysis")

            reason_count = attrition_df["Reason"].value_counts().reset_index()
            reason_count.columns = ["Reason","Count"]

            st.dataframe(reason_count)
            st.bar_chart(reason_count.set_index("Reason"))

            # ----------- HR ACTION PLAN (FINAL FIX) ----------- #
            st.markdown("---")
            st.subheader(" HR Action Plan (Based on Department)")

#  SAFETY: define dept first if not defined
            if "dept" not in locals():
                dept = "All"

#  ALWAYS DEFINE dept_df BEFORE USING
            if "Department" in df.columns:
                if dept != "All":
                    dept_df = df[df["Department"] == dept]
                    st.info(f" Analysis for Department: {dept}")
                else:
                    dept_df = df.copy()
                    st.info(" Analysis for All Departments")
            else:
                dept_df = df.copy()   # fallback safety

            actions = []
            reasons = []

# NOW SAFE TO USE dept_df
            if "MonthlyIncome" in dept_df.columns and dept_df["MonthlyIncome"].mean() < 30000:
                reasons.append("Employees are leaving due to low salary")
                actions.append(" Increase salary")

            if "WorkLifeBalance" in dept_df.columns and dept_df["WorkLifeBalance"].mean() < 2.5:
                reasons.append("Poor work-life balance")
                actions.append(" Reduce workload")

            if "JobSatisfaction" in dept_df.columns and dept_df["JobSatisfaction"].mean() < 2.5:
                reasons.append("Low job satisfaction")
                actions.append(" Improve engagement")

            if "PerformanceRating" in dept_df.columns and dept_df["PerformanceRating"].mean() < 2.5:
                reasons.append("Low performance")
                actions.append(" Provide training")

# fallback
            if not reasons:
                reasons.append("Employees leaving for better opportunities")
                actions.append(" Provide career growth")

# display
            st.subheader(" Why Employees Are Leaving")
            for r in reasons:
                st.warning(f" {r}")

            st.subheader(" HR Actions")
            for a in actions:
               st.success(f"{a}") 
    # ================= LAYOFF (UNCHANGED) ================= #
    if menu == "Layoff Prediction":

        st.title(" Layoff Analysis Dashboard")

        file = st.file_uploader("Upload Dataset", type=["csv","xlsx"], key="layoff")

        if file:

            df = pd.read_csv(file) if file.name.endswith(".csv") else pd.read_excel(file)

            df["Layoff"] = df["Layoff"].astype(str).str.lower().str.strip()
            layoff_df = df[df["Layoff"] == "yes"].copy()

            col1, col2 = st.columns(2)
            col1.metric("Total Employees", len(df))
            col2.metric("Layoff Count", len(layoff_df))

            selected_emp = st.selectbox("Choose Employee ID", layoff_df["EmployeeID"].unique())

            emp_data = layoff_df[layoff_df["EmployeeID"] == selected_emp].iloc[0]

            if "Name" in layoff_df.columns:
                st.subheader(f" {emp_data['Name']}")
            else:
                st.subheader(f"{selected_emp}")

            cols = st.columns(3)
            for i, (k, v) in enumerate(emp_data.items()):
                cols[i % 3].markdown(f"**{k}**  \n{v}")

            # UPDATED LOGIC (DYNAMIC EXPLANATION)
            st.markdown("---")

            reasons = []

            if emp_data.get("PerformanceRating", 3) < 2:
                reasons.append("Low Performance")

            if emp_data.get("JobSatisfaction", 3) < 2:
                reasons.append("Low Job Satisfaction")

            if emp_data.get("WorkLifeBalance", 3) < 2:
                reasons.append("Poor Work-Life Balance")

            if emp_data.get("MonthlyIncome", 30000) < 30000:
                reasons.append("Low Salary")

            if reasons:
                explanation = "This employee is at risk due to: " + ", ".join(reasons)
            else:
                explanation = "Employee is stable with good performance and satisfaction"

            if emp_data.get("PerformanceRating", 3) < 2:
                st.markdown("<h1 style='text-align:center; color:red;'>🔴 HIGH RISK</h1>", unsafe_allow_html=True)
                st.error(explanation)

            elif emp_data.get("JobSatisfaction", 3) < 2 or emp_data.get("WorkLifeBalance", 3) < 2:
                st.markdown("<h1 style='text-align:center; color:orange;'>🟡 MODERATE RISK</h1>", unsafe_allow_html=True)
                st.warning(explanation)

            else:
                st.markdown("<h1 style='text-align:center; color:lightgreen;'>🟢 LOW RISK</h1>", unsafe_allow_html=True)
                st.success(explanation)

            # SKILLS (UNCHANGED)
            st.markdown("---")
            st.subheader(" Required Skills (Personalized)")

            skills = []

            if emp_data.get("PerformanceRating", 3) < 2:
                skills.append("Improve Technical/Core Skills")

            if emp_data.get("MonthlyIncome", 30000) < 30000:
                skills.append("Learn High-Demand Skills (AI, Cloud, Data Science)")

            if emp_data.get("JobSatisfaction", 3) < 2:
                skills.append("Improve Communication & Teamwork")

            if emp_data.get("WorkLifeBalance", 3) < 2:
                skills.append("Time Management & Productivity")

            if not skills:
                skills.append("Upgrade to advanced technologies (AI, Cloud, DevOps)")

            for s in skills:
                st.info(f" {s}")
                
         # ================= GUEST DASHBOARD ================= #
    if menu == "Guest Dashboard":

        guest_name = st.session_state.get("guest_name", "Guest")

        # HEADER
        st.markdown(f"""
        <div style='text-align:center; padding:10px;'>
        <h2> Guest Dashboard</h2>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div style='text-align:center; margin-bottom:10px;'>
        Welcome <b>{guest_name}</b>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        file = st.file_uploader("Upload Employee Dataset", type=["csv","xlsx"])

        if file:

            df = pd.read_csv(file) if file.name.endswith(".csv") else pd.read_excel(file)

            required_cols = ["Attrition", "Layoff", "Department"]
            for col in required_cols:
                if col not in df.columns:
                    st.error(f"Dataset must contain '{col}' column")
                    return

            df["Attrition"] = df["Attrition"].astype(str).str.lower()
            df["Layoff"] = df["Layoff"].astype(str).str.lower()

            total = len(df)
            attr = df["Attrition"].value_counts().get("yes", 0)
            lay = df["Layoff"].value_counts().get("yes", 0)

            attr_rate = (attr / total) * 100
            lay_rate = (lay / total) * 100

            # OVERVIEW
            st.markdown("### OVERVIEW")

            c1, c2, c3, c4, c5 = st.columns(5)

            with c1:
                st.metric("Total Employees", total)
            with c2:
                st.metric("Attrition Rate", f"{attr_rate:.1f}%")
            with c3:
                st.metric("Employees Left", attr)
            with c4:
                st.metric("Layoff Rate", f"{lay_rate:.1f}%")
            with c5:
                st.metric("Employees Laid Off", lay)

            st.markdown("---")

                      # ===== PIE CHARTS =====
            st.markdown("### Department-wise Analysis")

            col1, col2 = st.columns(2)
            FIG_SIZE = (5, 5)

        # ATTRITION PIE
            with col1:
               attr_df = df[df["Attrition"] == "yes"]
               attr_dept = attr_df["Department"].value_counts()

               fig1, ax1 = plt.subplots(figsize=FIG_SIZE)
               ax1.pie(attr_dept, labels=attr_dept.index, autopct="%1.1f%%")
               ax1.set_title("Attrition by Department")
               ax1.axis("equal")  #  Ensures perfect circle

               st.pyplot(fig1, use_container_width=True)

        # LAYOFF PIE
            with col2:
               lay_df = df[df["Layoff"] == "yes"]
               lay_dept = lay_df["Department"].value_counts()

               fig2, ax2 = plt.subplots(figsize=FIG_SIZE)
               ax2.pie(lay_dept, labels=lay_dept.index, autopct="%1.1f%%")
               ax2.set_title("Layoff by Department")
               ax2.axis("equal")  #  Ensures perfect circle

               st.pyplot(fig2, use_container_width=True)

        # ===== ATTRITION INSIGHT =====
            st.markdown("###  ATTRITION INSIGHT")

            if attr_rate > 20:
               attr_msg = " High attrition detected. Employees are actively leaving — improve culture, salary, and growth."
            elif attr_rate > 10:
               attr_msg = "Moderate attrition. Employees are exploring better opportunities."
            else:
               attr_msg = " Strong retention. Employees are satisfied and stable."

            st.markdown(f"""
           <div style='background:#FFE5B4;padding:20px;border-radius:15px;color:black;'>
           <b>Total Attrition:</b> {attr} <br>
           <b>Attrition Rate:</b> {attr_rate:.2f}% <br><br>
           {attr_msg}
           </div>
            """, unsafe_allow_html=True)
        # ===== LAYOFF INSIGHT =====
            st.markdown("###  LAYOFF INSIGHT")

            if lay_rate > 15:
               lay_msg = " High layoffs — company restructuring. Employees must upskill."
            elif lay_rate > 8:
               lay_msg = " Moderate layoffs — performance matters."
            else:
               lay_msg = " Low layoffs — stable organization."

            st.markdown(f"""
             <div style='background:#D6EAF8;padding:20px;border-radius:15px;color:black;'>
             <b>Total Layoffs:</b> {lay} <br>
             <b>Layoff Rate:</b> {lay_rate:.2f}% <br><br>
            {lay_msg}
             </div>
            """, unsafe_allow_html=True)

        # ===== FINAL SUMMARY =====
            st.markdown("###  FINAL CAREER INSIGHT")

            st.markdown("""
            <div style='background:#D5F5E3;padding:25px;border-radius:15px;color:black;'
            ✔ Upskill continuously (AI, Cloud, Data Science)<br>
             ✔ Improve work-life balance & communication<br>
            ✔ High performers are least affected<br><br>
             Focus on growth to stay secure in your career
             </div>
             """, unsafe_allow_html=True)

        else:
           st.info("Upload dataset to view dashboard")
# ---------- SESSION ----------
if "logged_in" not in st.session_state:
    st.session_state["logged_in"]=False

menu = ["Login","Sign Up"]
choice = st.sidebar.selectbox("Menu", menu)

if st.session_state["logged_in"]:
    main_app()
else:
    if choice=="Login":
        login()
    else:
        signup()