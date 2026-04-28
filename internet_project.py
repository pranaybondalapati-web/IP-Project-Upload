import streamlit as st
import pandas as pd
import os
from datetime import datetime
import matplotlib.pyplot as plt

# -----------------------------
# File Storage Setup
# -----------------------------
DATA_FILE = "food_waste_data.csv"

if not os.path.exists(DATA_FILE):
    df_init = pd.DataFrame(columns=[
        "Date",
        "Restaurant Name",
        "Food Quantity (kg)",
        "Food Bank Assigned",
        "Status"
    ])
    df_init.to_csv(DATA_FILE, index=False)

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Internet Integrated Food Bank & Restaurant Waste Tracker",
    layout="wide"
)

st.title("Internet Integrated Food Bank & Restaurant Waste Tracker")

st.markdown("""
### Project Members:
- KRISHAV J S  
- PRANAY BONDALAPATI  
- RAHUL SRINIVASAN  
- VANKAYALA SURYA TEJA MILIND  

This platform allows restaurants to log surplus food and food banks to track donations in real-time.
""")

# -----------------------------
# Sidebar Navigation
# -----------------------------
menu = st.sidebar.selectbox(
    "Navigation",
    ["Restaurant Entry", "Food Bank Dashboard", "Analytics & Trends"]
)

# -----------------------------
# Load Data
# -----------------------------
df = pd.read_csv(DATA_FILE)

# -----------------------------
# Restaurant Entry Page
# -----------------------------
if menu == "Restaurant Entry":

    st.header("Restaurant Food Entry")

    restaurant_name = st.text_input("Restaurant Name")
    quantity = st.number_input("Food Quantity Available (kg)", min_value=0.0)
    food_bank = st.text_input("Food Bank Assigned")
    status = st.selectbox("Status", ["Available", "Collected"])

    if st.button("Submit Entry"):

        if restaurant_name and quantity > 0 and food_bank:
            new_entry = {
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Restaurant Name": restaurant_name,
                "Food Quantity (kg)": quantity,
                "Food Bank Assigned": food_bank,
                "Status": status
            }

            df = pd.concat([df, pd.DataFrame([new_entry])], ignore_index=True)
            df.to_csv(DATA_FILE, index=False)

            st.success("Entry Successfully Added!")
        else:
            st.error("Please fill all required fields.")

# -----------------------------
# Food Bank Dashboard
# -----------------------------
elif menu == "Food Bank Dashboard":

    st.header("Food Bank Monitoring Dashboard")

    st.subheader("Current Available Food")

    available_food = df[df["Status"] == "Available"]

    if not available_food.empty:
        st.dataframe(available_food)

        total_available = available_food["Food Quantity (kg)"].sum()
        st.metric("Total Available Food (kg)", total_available)
    else:
        st.info("No available food currently.")

    st.subheader("Update Status")

    if not df.empty:
        selected_index = st.number_input("Enter Row Index to Mark as Collected",
                                         min_value=0,
                                         max_value=len(df)-1,
                                         step=1)

        if st.button("Mark as Collected"):
            df.at[selected_index, "Status"] = "Collected"
            df.to_csv(DATA_FILE, index=False)
            st.success("Status Updated Successfully!")

# -----------------------------
# Analytics & Trends
# -----------------------------
elif menu == "Analytics & Trends":

    st.header("Food Waste Analytics & Trends")

    if not df.empty:

        df["Date"] = pd.to_datetime(df["Date"])
        df["Date Only"] = df["Date"].dt.date

        # Restaurant-wise Contribution
        st.subheader("Restaurant Contribution")

        restaurant_totals = df.groupby("Restaurant Name")["Food Quantity (kg)"].sum()

        fig2, ax2 = plt.subplots()
        ax2.bar(restaurant_totals.index, restaurant_totals.values)
        ax2.set_xlabel("Restaurant")
        ax2.set_ylabel("Total Food Donated (kg)")
        ax2.set_title("Restaurant-wise Food Contribution")
        plt.xticks(rotation=45)

        st.pyplot(fig2)

        # Food Bank Distribution
        st.subheader("Food Bank Distribution")

        bank_totals = df.groupby("Food Bank Assigned")["Food Quantity (kg)"].sum()

        fig3, ax3 = plt.subplots()
        ax3.pie(bank_totals.values, labels=bank_totals.index, autopct='%1.1f%%')
        ax3.set_title("Food Distribution Across Food Banks")

        st.pyplot(fig3)

    else:
        st.info("No data available for analysis yet.")

    