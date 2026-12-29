import time
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
import streamlit as st

st.set_page_config(page_title="OSRS Efficiency Dashboard", page_icon="⚔️", layout="wide")
st.title("⚔️ OSRS Efficiency & Profit Dashboard")

@st.cache_data(ttl=30)
def get_ge_prices():
    base = "https://prices.runescape." + "wiki"
    endpoint = "/api/v1/osrs/latest"
    headers = {"User-Agent": "OSRS_Streamlit_Dashboard - PythonLearning"}
    return requests.get(base + endpoint, headers=headers).json()["data"]

data = get_ge_prices()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔮 Battlestaff Alchs",
    "🐉 Vorkath Tracker",
    "💍 BAD AFKER Rings",
    "📊 Hiscores & Levels",
    "🚨 Live GE Alerts"
])

# === TAB 1: BATTLESTAFF CRAFTING + HIGH ALCH (BOND BUILDER + PROTECTOR) ===
with tab1:
    st.subheader("Battlestaff Crafting + High Alch Planner")
    
    live_bond_price = data["13190"]["high"]
    
    col1, col2 = st.columns(2)
    with col1:
        cash_stack = st.number_input("Current Cash Stack (GP)", value=3500000, step=100000)
        extra_cushion = st.number_input("Extra Cash Cushion Above Bond (GP)", value=0, step=100000)
        bond_goal = live_bond_price + extra_cushion
    with col2:
        include_zaff = st.checkbox("Include Zaff Daily Staffs (7,000 GP)", value=True)
        zaff_count = st.number_input("Zaff Staffs Quantity", value=120, step=120, disabled=not include_zaff)

    plain_staff = data["1391"]["high"]
    nature = data["561"]["high"]
    alch_val = 9300
    active_zaff = zaff_count if include_zaff else 0
    zaff_bonus = (plain_staff - 7000) * active_zaff

    st.info(f"**Live GE:** Bond: **{live_bond_price:,} GP** | Plain Staff: **{plain_staff:,} GP** | Nature Rune: **{nature:,} GP**" + (f" | **Zaff Bonus:** +{zaff_bonus:,} GP!" if active_zaff > 0 else ""))

    orbs = {
        "Water battlestaff": ["571", 100.0],
        "Earth battlestaff": ["575", 112.5],
        "Fire battlestaff":  ["569", 125.0],
        "Air battlestaff":   ["573", 137.5]
    }

    # MODE A: Building up toward a Bond (Cash is under Bond Goal)
    if cash_stack < bond_goal:
        gp_needed_for_bond = bond_goal - cash_stack
        st.warning(f"🎯 **Bond Builder Mode:** You have **{cash_stack:,} GP** to work with and need **{gp_needed_for_bond:,} GP** more profit to hit your **{bond_goal:,} GP** Bond goal!")

        for name, info in orbs.items():
            orb_cost = data[info[0]]["high"]
            xp = info[1]
            ge_cost = plain_staff + orb_cost + nature
            ge_prof = alch_val - ge_cost
            zaff_cost = 7000 + orb_cost + nature
            zaff_prof = alch_val - zaff_cost

            if cash_stack < (active_zaff * zaff_cost):
                buy_now_zaff = cash_stack // zaff_cost
                buy_now_ge = 0
                run_profit = buy_now_zaff * zaff_prof
            else:
                buy_now_zaff = active_zaff
                buy_now_ge = (cash_stack - (active_zaff * zaff_cost)) // ge_cost
                run_profit = (buy_now_zaff * zaff_prof) + (buy_now_ge * ge_prof)

            total_buy_now = buy_now_zaff + buy_now_ge

            with st.expander(f"{name} — GE Profit: {ge_prof:+} GP | Zaff Profit: {zaff_prof:+} GP", expanded=(name in ["Water battlestaff", "Earth battlestaff"])):
                st.write(f"**This Run (With Your {cash_stack:,} GP):** Buy **{buy_now_zaff}** Zaff + **{buy_now_ge}** GE = **{total_buy_now:,} staffs** → Makes **{run_profit:+,} GP** profit (+{total_buy_now * xp:,.1f} Craft XP)")
                
                if ge_prof > 0:
                    profit_after_zaff = max(0, gp_needed_for_bond - (active_zaff * zaff_prof))
                    extra_ge_needed = (profit_after_zaff // ge_prof) + 1 if profit_after_zaff > 0 else 0
                    total_staffs_for_bond = active_zaff + extra_ge_needed
                    loops_needed = total_staffs_for_bond / max(1, total_buy_now)
                    st.write(f"**Full Road to Bond ({gp_needed_for_bond:,} GP needed):** Craft & alch **{total_staffs_for_bond:,} total staffs** (~**{loops_needed:.1f}** full cash-stack runs)")
                else:
                    st.error("Negative GE margin right now—stick to Water or Earth orbs for Bond profit!")

    # MODE B: Bond Already Secured (Cash is above Bond Goal)
    else:
        spendable = cash_stack - bond_goal
        st.success(f"✅ **Bond Secured ({bond_goal:,} GP protected)!** Spendable Cash Above Bond: **{spendable:,} GP**")

        for name, info in orbs.items():
            orb_cost = data[info[0]]["high"]
            xp = info[1]
            ge_cost = plain_staff + orb_cost + nature
            ge_prof = alch_val - ge_cost
            zaff_cost = 7000 + orb_cost + nature
            zaff_prof = alch_val - zaff_cost

            cash_left = spendable - (active_zaff * zaff_cost)
            with st.expander(f"{name} — GE Profit: {ge_prof:+} GP | Zaff Profit: {zaff_prof:+} GP", expanded=(name == "Earth battlestaff")):
                if cash_left < 0:
                    st.warning(f"Can only afford **{spendable // zaff_cost}** of your {active_zaff} Zaff staffs above your bond buffer.")
                else:
                    extra_ge = cash_left // ge_cost
                    total_staffs = active_zaff + extra_ge
                    total_profit = (active_zaff * zaff_prof) + (extra_ge * ge_prof)
                    st.write(f"**Buy Plan:** {active_zaff} Zaff + {extra_ge} GE = **{total_staffs:,} total staffs**")
                    st.write(f"**Total Batch Profit:** {total_profit:,} GP | **Total Craft XP:** {total_staffs * xp:,.1f} XP")

# === TAB 2: VORKATH GOAL TRACKER ===
with tab2:
    st.subheader("Vorkath Goal & Grind Tracker")
    c1, c2, c3 = st.columns(3)
    goal_gp = c1.number_input("Target GP Needed", value=max(1000000, live_bond_price - cash_stack), step=500000)
    avg_kill = c2.number_input("Avg GP per Kill", value=135000, step=5000)
    kc_hr = c3.number_input("Kills per Hour", value=20, step=1)

    kills_needed = (goal_gp // avg_kill) + 1
    m1, m2, m3 = st.columns(3)
    m1.metric("Kills Needed", f"{kills_needed:,} KC")
    m2.metric("Est. Trips (~3 kc/trip)", f"{kills_needed / 3:.1f} trips")
    m3.metric("Est. Grind Time", f"{kills_needed / kc_hr:.1f} hrs")

# === TAB 3: BAD AFKER SAPPHIRE RINGS ===
with tab3:
    st.subheader("BAD AFKER: Sapphire Ring & Recoil Alt Tracker")
    c1, c2 = st.columns(2)
    rings_left = c1.number_input("Rings Remaining in Batch", value=9588, step=500)
    enchant_recoil = c2.checkbox("Enchant into Rings of Recoil", value=True)

    gold = data["2357"]["high"]
    sapph = data["1607"]["high"]
    s_ring = data["1637"]["high"]
    r_ring = data["2550"]["high"]
    cosmic = data["564"]["high"]

    smelt_cost = gold + sapph
    st.caption(f"Live Prices — Gold Bar: {gold} GP | Sapphire: {sapph} GP | Cosmic Rune: {cosmic} GP")

    if enchant_recoil:
        profit_each = int(r_ring * 0.98) - (smelt_cost + cosmic)
        m1, m2, m3 = st.columns(3)
        m1.metric("Net Profit / Ring (After 2% Tax)", f"{profit_each:+} GP")
        m2.metric("Total Batch Profit", f"{profit_each * rings_left:,} GP")
        m3.metric("Total XP", f"{rings_left * 50:,} Craft / {rings_left * 17.5:,.0f} Magic")
    else:
        profit_each = int(s_ring * 0.98) - smelt_cost
        m1, m2, m3 = st.columns(3)
        m1.metric("Net Profit / Ring (After 2% Tax)", f"{profit_each:+} GP")
        m2.metric("Total Batch Profit", f"{profit_each * rings_left:,} GP")
        m3.metric("Total Craft XP", f"{rings_left * 50:,} XP")

# === TAB 4: CHARACTER HISCORES ===
with tab4:
    st.subheader("Character Hiscores & Level-Up Countdown")
    c1, c2, c3 = st.columns(3)
    rsn = c1.selectbox("Select Account", ["13IGNUT", "BAD AFKER"])
    custom_rsn = c1.text_input("Or type another RSN:", value="")
    active_rsn = custom_rsn.strip() if custom_rsn.strip() else rsn
    target_craft = c2.number_input("Target Crafting Level", value=85, min_value=2, max_value=99)
    target_magic = c3.number_input("Target Magic Level", value=86, min_value=2, max_value=99)

    def xp_for_level(lvl):
        return sum(int(i + 300 * (2 ** (i / 7.0))) for i in range(1, lvl)) // 4

    hiscore_url = "https://secure.runescape." + f"com/m=hiscore_oldschool/index_lite.json?player={active_rsn}"
    res = requests.get(hiscore_url)
    if res.status_code != 200:
        st.error(f"Could not find '{active_rsn}' on the OSRS Hiscores.")
    else:
        p_data = res.json()
        skills = {s["name"]: s for s in p_data["skills"]}
        activities = {a["name"]: a for a in p_data["activities"]}

        craft = skills["Crafting"]
        magic = skills["Magic"]
        vork = activities.get("Vorkath", {"score": -1})

        craft_left = max(0, xp_for_level(target_craft) - craft["xp"])
        magic_left = max(0, xp_for_level(target_magic) - magic["xp"])

        m1, m2, m3 = st.columns(3)
        m1.metric(f"Crafting (Lvl {craft['level']})", f"{craft['xp']:,} XP", f"{craft_left:,} XP to {target_craft}", delta_color="off")
        m2.metric(f"Magic (Lvl {magic['level']})", f"{magic['xp']:,} XP", f"{magic_left:,} XP to {target_magic}", delta_color="off")
        m3.metric("Vorkath KC", f"{vork['score']:,} KC" if vork["score"] > 0 else "Unranked")

        st.write(f"**Crafting Actions Left:** {int(craft_left // 112.5) + 1:,} Earth battlestaves **OR** {int(craft_left // 50) + 1:,} Sapphire rings")
        st.write(f"**Magic Actions Left:** {int(magic_left // 65) + 1:,} High Alchs **OR** {int(magic_left // 17.5) + 1:,} Recoil enchants")

# === TAB 5: LIVE 30s AUTO-REFRESHING GE ALERTS ===
with tab5:
    st.subheader("Live Auto-Refreshing GE Margin Ticker (30s)")
    c1, c2, c3 = st.columns(3)
    ticker_on = c1.toggle("Auto-Refresh Active (30s)", value=False)
    target_staff_gp = c2.number_input("Battlestaff Alert Target (GP)", value=350, step=10)
    target_recoil_gp = c3.number_input("Recoil Ring Alert Target (GP)", value=200, step=10)
now_pst = datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%I:%M:%S %p")
st.caption(f"Last Checked: {now_pst} PST | Live Bond Price: {live_bond_price:,} GP")
orbs_live = {"Water": "571", "Earth": "575", "Fire": "569", "Air": "573"}
cols = st.columns(5)
for idx, (elem, orb_id) in enumerate(orbs_live.items()):
prof = 9300 - (plain_staff + data[orb_id]["high"] + nature)
cols[idx].metric(f"{elem} Staff", f"{prof:+} GP")
if prof >= target_staff_gp:
st.success(f"🚨 BUY NOW! {elem} Battlestaves hit {prof:+} GP profit (Target: {target_staff_gp} GP)!")
recoil_prof = int(data["2550"]["high"] * 0.98) - (data["2357"]["high"] + data["1607"]["high"] + data["564"]["high"])
cols[4].metric("Recoil Ring", f"{recoil_prof:+} GP")
if recoil_prof >= target_recoil_gp:
st.success(f"🚨 BUY NOW! Rings of Recoil hit {recoil_prof:+} GP profit (Target: {target_recoil_gp} GP)!")
if ticker_on:
time.sleep(30)
st.rerun()
