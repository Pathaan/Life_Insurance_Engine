import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="ULIP Actuarial Projection",
    page_icon="📊",
    layout="wide",
)

st.title("ULIP Actuarial Projection")
st.caption("Unit Fund and Non-Unit Fund expected-profit illustration")

# -----------------------------
# Sidebar: policy assumptions
# -----------------------------
st.sidebar.header("Policy assumptions")

entry_age = st.sidebar.number_input("Entry age", min_value=18, max_value=100, value=50, step=1)
policy_term = st.sidebar.number_input("Policy term (years)", min_value=1, max_value=100, value=20, step=1)
premium_payment_term = st.sidebar.number_input(
    "Premium payment term (years)",
    min_value=1,
    max_value=int(policy_term),
    value=min(20, int(policy_term)),
    step=1,
)
annual_premium = st.sidebar.number_input("Annual premium (₹)", min_value=1.0, value=2000.0, step=100.0)
sum_assured = st.sidebar.number_input("Sum assured (₹)", min_value=1.0, value=5000.0, step=500.0)

st.sidebar.subheader("Charges and rates")
bid_offer_spread = st.sidebar.number_input("Bid/offer spread", min_value=0.0, max_value=0.99, value=0.05, step=0.01, format="%.4f")
first_year_allocation = st.sidebar.number_input("First-year allocation", min_value=0.0, max_value=1.0, value=0.60, step=0.01, format="%.4f")
renewal_allocation = st.sidebar.number_input("Renewal allocation", min_value=0.0, max_value=1.0, value=0.98, step=0.01, format="%.4f")
management_charge = st.sidebar.number_input("Management charge", min_value=0.0, max_value=1.0, value=0.01, step=0.001, format="%.4f")
unit_growth_rate = st.sidebar.number_input("Unit fund growth rate", min_value=-0.99, max_value=2.0, value=0.06, step=0.01, format="%.4f")
interest_non_unit = st.sidebar.number_input("Non-unit fund interest rate", min_value=-0.99, max_value=2.0, value=0.06, step=0.01, format="%.4f")

st.sidebar.subheader("Expenses")
initial_expense = st.sidebar.number_input("Initial expense (₹)", min_value=0.0, value=1150.0, step=50.0)
renewal_expense_base = st.sidebar.number_input("Year-2 renewal expense (₹)", min_value=0.0, value=75.0, step=5.0)
expense_inflation = st.sidebar.number_input("Renewal expense inflation", min_value=-0.99, max_value=2.0, value=0.04, step=0.01, format="%.4f")

st.sidebar.subheader("Policy details")
policy_type = st.sidebar.text_input("Policy type", value="Regular Premium ULIP")
premium_timing = st.sidebar.selectbox("Premium timing", ["Beginning of year", "End of year"])
benefit_type = st.sidebar.selectbox(
    "Death benefit",
    ["Higher of Sum Assured or Fund Value", "Sum Assured only", "Sum Assured plus Fund Value"],
)

st.sidebar.divider()
st.sidebar.subheader("Mortality table")
mortality_file = st.sidebar.file_uploader(
    "Upload mortality table (.xlsx or .csv)",
    type=["xlsx", "xls", "csv"],
    help="The table must contain columns named Age and qx. qx should be a decimal probability, e.g. 0.0027.",
)

# -----------------------------
# Helpers
# -----------------------------
def load_mortality_table(uploaded_file):
    if uploaded_file is None:
        return None
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        table = pd.read_csv(uploaded_file)
    else:
        table = pd.read_excel(uploaded_file)

    # Tolerate column-name case and surrounding whitespace.
    rename_map = {col: str(col).strip() for col in table.columns}
    table = table.rename(columns=rename_map)
    lower_map = {str(col).strip().lower(): col for col in table.columns}

    age_col = lower_map.get("age")
    qx_col = lower_map.get("qx")
    if age_col is None or qx_col is None:
        raise ValueError("Mortality file must contain columns named 'Age' and 'qx'.")

    table = table[[age_col, qx_col]].copy()
    table.columns = ["Age", "qx"]
    table["Age"] = pd.to_numeric(table["Age"], errors="coerce")
    table["qx"] = pd.to_numeric(table["qx"], errors="coerce")
    table = table.dropna(subset=["Age", "qx"])
    table["Age"] = table["Age"].astype(int)

    if table.empty:
        raise ValueError("No valid Age/qx rows were found in the mortality file.")
    if ((table["qx"] < 0) | (table["qx"] > 1)).any():
        raise ValueError("Mortality qx values must be between 0 and 1.")
    if table["Age"].duplicated().any():
        raise ValueError("Mortality table contains duplicate ages.")

    return table.set_index("Age")["qx"].to_dict()


def build_projections():
    years = np.arange(1, int(policy_term) + 1)

    # Unit Fund projection
    unit_rows = []
    closing_unit_fund = 0.0

    for year in years:
        premium = annual_premium if year <= premium_payment_term else 0.0
        allocation_rate = first_year_allocation if year == 1 else renewal_allocation
        premium_allocated = premium * allocation_rate

        # Premium is assumed to be received at the beginning of the year.
        cost_of_allocation = premium_allocated * (1 - bid_offer_spread)
        fund_after_allocation = closing_unit_fund + cost_of_allocation
        fund_before_management = fund_after_allocation * (1 + unit_growth_rate)
        management_charge_amount = fund_before_management * management_charge
        closing_unit_fund = fund_before_management - management_charge_amount

        unit_rows.append({
            "Year": int(year),
            "Age": int(entry_age + year - 1),
            "Premium": premium,
            "Allocation Rate": allocation_rate if premium > 0 else 0.0,
            "Premium Allocated": premium_allocated,
            "Cost of Allocation": cost_of_allocation,
            "Fund After Allocation": fund_after_allocation,
            "Fund Before Management Charge": fund_before_management,
            "Management Charge": management_charge_amount,
            "Fund at End Year": closing_unit_fund,
        })

    unit_df = pd.DataFrame(unit_rows)

    # Non-Unit expected-profit projection, following the user's current
    # annual expected-profit approach. This is not a rolled-forward NUF balance.
    nuf_rows = []
    mortality_missing_ages = []

    for year in years:
        premium = annual_premium if year <= premium_payment_term else 0.0
        if year == 1:
            allocation_rate = first_year_allocation
            expenses = initial_expense
        else:
            allocation_rate = renewal_allocation
            expenses = renewal_expense_base * ((1 + expense_inflation) ** (year - 2))

        premium_allocated = premium * allocation_rate
        cost_of_allocation = premium_allocated * (1 - bid_offer_spread)
        premium_less_allocation_cost = premium - cost_of_allocation

        unit_row = unit_df.loc[unit_df["Year"] == year].iloc[0]
        management_charge_income = float(unit_row["Management Charge"])
        unit_fund_value = float(unit_row["Fund at End Year"])

        attained_age = int(entry_age + year - 1)

        qx = np.nan
        sum_at_risk = np.nan
        expected_death_cost = np.nan
        if mortality_qx_by_age is not None:
            if attained_age in mortality_qx_by_age:
                qx = float(mortality_qx_by_age[attained_age])
                if benefit_type == "Higher of Sum Assured or Fund Value":
                    sum_at_risk = max(sum_assured - unit_fund_value, 0.0)
                elif benefit_type == "Sum Assured only":
                    sum_at_risk = sum_assured
                else:
                    # Under SA + fund value, the additional amount at risk
                    # over the fund is the sum assured.
                    sum_at_risk = sum_assured
                expected_death_cost = sum_at_risk * qx
            else:
                mortality_missing_ages.append(attained_age)

        # Matches the user's current formula: interest on this year's
        # premium less allocation cost and expenses only.
        interest_base = premium_less_allocation_cost - expenses
        interest = interest_base * interest_non_unit

        expected_profit = (
            premium_less_allocation_cost
            - expenses
            + interest
            + management_charge_income
        )
        if not np.isnan(expected_death_cost):
            expected_profit -= expected_death_cost

        nuf_rows.append({
            "Year": int(year),
            "Age": attained_age,
            "Premium": premium,
            "Premium Allocated": premium_allocated,
            "Premium Less Cost of Allocation": premium_less_allocation_cost,
            "Expenses": expenses,
            "Interest Base": interest_base,
            "Interest": interest,
            "Management Charge": management_charge_income,
            "Mortality Rate": qx,
            "Unit Fund Value": unit_fund_value,
            "Sum at Risk": sum_at_risk,
            "Expected Death Cost": expected_death_cost,
            "Expected Profit": expected_profit,
        })

    nuf_df = pd.DataFrame(nuf_rows)
    return unit_df, nuf_df, sorted(set(mortality_missing_ages))


# -----------------------------
# Assumptions overview
# -----------------------------
st.subheader("Policy overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Entry age", f"{entry_age}")
c2.metric("Maturity age", f"{entry_age + policy_term}")
c3.metric("Policy term", f"{policy_term} years")
c4.metric("Scheduled premiums", f"₹{annual_premium * premium_payment_term:,.0f}")

with st.expander("View assumptions", expanded=False):
    assumptions_df = pd.DataFrame({
        "Parameter": [
            "Entry Age", "Policy Term", "Premium Payment Term", "Annual Premium",
            "Sum Assured", "Bid/Offer Spread", "First Year Allocation",
            "Renewal Allocation", "Management Charge", "Unit Growth Rate",
            "Interest Non-Unit", "Initial Expense", "Year-2 Renewal Expense",
            "Renewal Expense Inflation", "Premium Timing", "Policy Type",
            "Death Benefit", "Currency",
        ],
        "Assumption": [
            entry_age, policy_term, premium_payment_term, annual_premium,
            sum_assured, bid_offer_spread, first_year_allocation,
            renewal_allocation, management_charge, unit_growth_rate,
            interest_non_unit, initial_expense, renewal_expense_base,
            expense_inflation, premium_timing, policy_type, benefit_type, "INR",
        ],
    })
    st.dataframe(assumptions_df, use_container_width=True, hide_index=True)

# -----------------------------
# Run calculations
# -----------------------------
if st.button("Calculate projections", type="primary", use_container_width=True):
    try:
        if premium_payment_term > policy_term:
            st.error("Premium payment term cannot exceed policy term.")
            st.stop()

        mortality_qx_by_age = load_mortality_table(mortality_file)
        unit_df, nuf_df, missing_ages = build_projections()

        st.session_state["unit_df"] = unit_df
        st.session_state["nuf_df"] = nuf_df
        st.session_state["missing_ages"] = missing_ages
        st.session_state["mortality_loaded"] = mortality_qx_by_age is not None
    except Exception as exc:
        st.error(f"Unable to calculate projections: {exc}")

if "unit_df" in st.session_state and "nuf_df" in st.session_state:
    unit_df = st.session_state["unit_df"]
    nuf_df = st.session_state["nuf_df"]
    missing_ages = st.session_state.get("missing_ages", [])

    st.divider()
    st.subheader("Projection results")

    tab_unit, tab_nuf, tab_chart, tab_notes = st.tabs([
        "Unit Fund", "Non-Unit Fund", "Charts", "Model notes"
    ])

    with tab_unit:
        st.markdown("#### Unit Fund cash-flow projection")
        m1, m2 = st.columns(2)
        m1.metric("Final unit fund", f"₹{unit_df['Fund at End Year'].iloc[-1]:,.2f}")
        m2.metric("Total management charges", f"₹{unit_df['Management Charge'].sum():,.2f}")
        st.dataframe(
            unit_df.style.format({
                col: "₹{:,.2f}" for col in unit_df.columns
                if col not in ["Year", "Age", "Allocation Rate"]
            }).format({"Allocation Rate": "{:.2%}"}),
            use_container_width=True,
            hide_index=True,
        )
        st.download_button(
            "Download Unit Fund CSV",
            data=unit_df.to_csv(index=False).encode("utf-8"),
            file_name="unit_fund_projection.csv",
            mime="text/csv",
        )

    with tab_nuf:
        st.markdown("#### Non-Unit Fund expected-profit projection")
        if not st.session_state.get("mortality_loaded", False):
            st.warning(
                "No mortality table was uploaded. Expected death cost and "
                "mortality rate are blank, so expected profit excludes mortality cost."
            )
        elif missing_ages:
            st.warning(
                "The mortality table does not contain these attained ages: "
                + ", ".join(map(str, missing_ages))
                + ". Expected death cost is blank for those years."
            )

        n1, n2 = st.columns(2)
        n1.metric("Total expected profit", f"₹{nuf_df['Expected Profit'].sum():,.2f}")
        n2.metric("Year-1 expected profit", f"₹{nuf_df['Expected Profit'].iloc[0]:,.2f}")

        nuf_format = {
            col: "₹{:,.2f}"
            for col in nuf_df.columns
            if col not in ["Year", "Age", "Mortality Rate"]
        }
        st.dataframe(
            nuf_df.style.format(nuf_format).format({"Mortality Rate": "{:.5}"}),
            use_container_width=True,
            hide_index=True,
        )
        st.download_button(
            "Download Non-Unit Fund CSV",
            data=nuf_df.to_csv(index=False).encode("utf-8"),
            file_name="non_unit_fund_projection.csv",
            mime="text/csv",
        )

    with tab_chart:
        st.markdown("#### Fund and profit trends")
        chart_col1, chart_col2 = st.columns(2)
        with chart_col1:
            st.markdown("**Unit fund at end of year**")
            st.line_chart(unit_df.set_index("Year")[["Fund at End Year"]])
        with chart_col2:
            st.markdown("**Annual expected profit**")
            st.bar_chart(nuf_df.set_index("Year")[["Expected Profit"]])
        st.markdown("**Annual charges and expenses**")
        chart_data = nuf_df.set_index("Year")[["Expenses", "Management Charge", "Expected Death Cost"]].fillna(0)
        st.line_chart(chart_data)

    with tab_notes:
        st.markdown("#### Important modelling assumptions")
        st.write(
            "- The projection includes every policy year from year 1 through the full policy term."
        )
        st.write(
            "- Premiums are modelled only during the premium payment term; later premiums are zero."
        )
        st.write(
            "- Premium is assumed to be received at the beginning of the year. The selected timing label is descriptive; changing it does not currently change the calculation timing."
        )
        st.write(
            "- Unit fund growth is applied after premium allocation, followed by the management charge."
        )
        st.write(
            "- Non-unit expected profit follows the annual formula in the supplied model. It does not yet roll forward an opening non-unit fund balance."
        )
        st.write(
            "- Interest is currently calculated on this year's premium less allocation cost and expenses, matching the supplied calculation."
        )
        st.write(
            "- For the 'Higher of Sum Assured or Fund Value' benefit, sum at risk is max(sum assured minus unit fund value, 0)."
        )
        st.write(
            "- For 'Sum Assured plus Fund Value', the simplified additional amount at risk is taken as the sum assured. Confirm this definition against the product specification."
        )
        st.write(
            "- This is an educational projection, not a validated pricing, reserving, or policy administration model."
        )

    combined = unit_df.merge(
        nuf_df[["Year", "Expected Death Cost", "Expected Profit"]],
        on="Year",
        how="left",
    )
    st.download_button(
        "Download combined projection CSV",
        data=combined.to_csv(index=False).encode("utf-8"),
        file_name="ulip_combined_projection.csv",
        mime="text/csv",
    )
else:
    st.info("Adjust the assumptions, upload your mortality table, then click **Calculate projections**.")

st.caption(
    "Mortality file format: an Excel or CSV table with columns named Age and qx. "
    "Enter qx as a probability between 0 and 1."
)
