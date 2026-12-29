import time
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
import streamlit as st

st.set_page_config(page_title="OSRS Efficiency Dashboard", page_icon="⚔️", layout="wide")
st.title("⚔️ OSRS Efficiency & Profit Dashboard")

# --- AUTO-SAVE & LOAD INPUTS FROM BROWSER URL ---
qp = st.query_params
def get_saved_int(key, default):
    try:
        return int(qp.get(key, default))
    except ValueError:
        return default

@st.cache_data(ttl=30)
def get_ge_prices():
    base = "https://prices.runescape." + "wiki"
    headers = {"User-Agent": "OSRS_Streamlit_Dashboard - PythonLearning"}
    return requests.get(base + "/api/v1/osrs/latest", headers=headers).json()["data"]

data = get_ge_prices()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔮 Battlestaff Alchs",
    "🐉 Vorkath Tracker",
    "💍 Sapphire Rings",
    "📊 Hiscores & Levels",
    "🚨 Live GE Alerts"
])

# === TAB 1: BATTLESTAFF CRAFTING + HIGH ALCH (FULL INVENTORY + BOND PLANNER) ===
with tab1:
    st.subheader("Battlestaff Crafting + High Alch Planner")
    live_bond_price = data["13190"]["high"]
    plain_staff = data["1391"]["high"]
    nature = data["561"]["high"]
    water_orb = data["571"]["high"]
    earth_orb = data["575"]["high"]
    fire_orb = data["569"]["high"]
    air_orb = data["573"]["high"]
    alch_val = 9300

    col1, col2, col3 = st.columns(3)
    with col1:
        cash_stack = st.number_input("Current Cash Stack (GP)", value=get_saved_int("cash", 0), step=100000)
        extra_cushion = st.number_input("Extra Cash Cushion Above Old school bond (GP)", value=get_saved_int("cushion", 0), step=100000)
        bond_goal = live_bond_price + extra_cushion
    with col2:
        owned_plain = st.number_input("Owned Battlestaff", value=get_saved_int("plain", 0), step=10)
        owned_orbs = st.number_input("Owned Orbs", value=get_saved_int("orbs", 0), step=10)
        owned_orb_type = st.selectbox("Owned Orb Type", ["Earth orb", "Water orb", "Fire orb", "Air orb"], index=0)
    with col3:
        owned_finished = st.number_input("Owned Elemental Battlestaves (Ready to Alch)", value=get_saved_int("finished", 0), step=10)
        owned_natures = st.number_input("Owned Nature rune", value=get_saved_int("natures", 0), step=500)
        include_zaff = st.checkbox("Include Zaff Daily Battlestaff (7,000 GP)", value=False)
        zaff_choice = st.selectbox(
            "Zaff Daily Tier / Amount",
            ["120 (Elite)", "60 (Hard)", "30 (Medium)", "15 (Easy)", "Custom"],
            index=0,
            disabled=not include_zaff
        )
        if zaff_choice == "Custom":
            zaff_count = st.number_input("Custom Zaff Battlestaff Quantity", value=get_saved_int("zaff", 0), step=15, disabled=not include_zaff)
        else:
            zaff_count = int(zaff_choice.split()[0])

    active_zaff = zaff_count if include_zaff else 0
    zaff_bonus = (plain_staff - 7000) * active_zaff
    finished_alch_cash = owned_finished * alch_val

    st.info(
        f"**Live GE:** Old school bond: **{live_bond_price:,} GP** | Battlestaff: **{plain_staff:,} GP** | Nature rune: **{nature:,} GP**"
        + (f" | **Zaff Bonus:** +{zaff_bonus:,} GP!" if active_zaff > 0 else "")
        + f"\n\n**Live Orbs:** Water orb: **{water_orb:,} GP** | Earth orb: **{earth_orb:,} GP** | Fire orb: **{fire_orb:,} GP** | Air orb: **{air_orb:,} GP**"
    )

    if owned_finished > 0 or owned_plain > 0 or owned_orbs > 0:
        st.caption(f"🎒 **Current Stock:** **{owned_finished:,}** Elemental battlestaves (= **{finished_alch_cash:,} GP** in alchs!) | **{owned_plain:,}** Battlestaff | **{owned_orbs:,}** {owned_orb_type} | **{owned_natures:,}** Nature rune")

    orbs = {
        "Water battlestaff": [water_orb, 100.0, "Water orb"],
        "Earth battlestaff": [earth_orb, 112.5, "Earth orb"],
        "Fire battlestaff":  [fire_orb, 125.0, "Fire orb"],
        "Air battlestaff":   [air_orb, 137.5, "Air orb"]
    }

    total_liquid_value = cash_stack + finished_alch_cash

    if total_liquid_value < bond_goal:
        gp_needed_for_bond = bond_goal - total_liquid_value
        st.warning(f"🎯 **Old school bond Builder Mode:** Liquid GP + Finished Alchs = **{total_liquid_value:,} GP** — need **{gp_needed_for_bond:,} GP** more profit to hit your **{bond_goal:,} GP** Old school bond!")
    else:
        spendable = total_liquid_value - bond_goal
        st.success(f"✅ **Old school bond Secured ({bond_goal:,} GP protected)!** Spendable Cash + Alchs Above Bond: **{spendable:,} GP**")

    for name, info in orbs.items():
        orb_cost = info[0]
        xp = info[1]
        orb_name = info[2]
        rune_fee = 0 if owned_natures > 0 else nature
        ge_cost = plain_staff + orb_cost + rune_fee
        ge_prof = alch_val - ge_cost
        zaff_cost = 7000 + orb_cost + rune_fee
        zaff_prof = alch_val - zaff_cost

        matching_orbs = owned_orbs if orb_name == owned_orb_type else 0
        free_pairs = min(owned_plain, matching_orbs)
        unpaired_plain = owned_plain - free_pairs
        unpaired_orbs = matching_orbs - free_pairs

        free_pairs_profit = free_pairs * (alch_val - rune_fee)

        need_orbs_cost = unpaired_plain * (orb_cost + rune_fee)
        need_staffs_cost = unpaired_orbs * (plain_staff + rune_fee)
        step2_cost = need_orbs_cost + need_staffs_cost
        step2_profit = (unpaired_plain * (alch_val - (orb_cost + rune_fee))) + (unpaired_orbs * (alch_val - (plain_staff + rune_fee)))

        cash_after_step2 = cash_stack - step2_cost
        if cash_after_step2 < 0:
            buy_zaff = 0
            buy_ge = 0
            extra_affordable = cash_stack // max(1, (orb_cost + rune_fee))
            total_craft_staffs = free_pairs + extra_affordable
            run_profit = finished_alch_cash + free_pairs_profit + (extra_affordable * (alch_val - (orb_cost + rune_fee)))
        else:
            cash_after_zaff = cash_after_step2 - (active_zaff * zaff_cost)
            if cash_after_zaff < 0:
                buy_zaff = cash_after_step2 // zaff_cost
                buy_ge = 0
            else:
                buy_zaff = active_zaff
                buy_ge = cash_after_zaff // ge_cost

            total_craft_staffs = free_pairs + unpaired_plain + unpaired_orbs + buy_zaff + buy_ge
            run_profit = finished_alch_cash + free_pairs_profit + step2_profit + (buy_zaff * zaff_prof) + (buy_ge * ge_prof)

        total_alchs = owned_finished + total_craft_staffs

        with st.expander(f"{name} — {orb_name}: {orb_cost:,} GP | New GE Profit: {ge_prof:+} GP", expanded=(orb_name == owned_orb_type)):
            st.write(f"**Step 1 (Ready Stock):** Alch **{owned_finished:,}** {name} + craft **{free_pairs:,}** owned Battlestaff / {orb_name} pairs → **+{finished_alch_cash + free_pairs_profit:,} GP**")
            st.write(f"**Step 2 (Complete Partial Stock):** Buy **{unpaired_plain:,}** {orb_name} + **{unpaired_orbs:,}** Battlestaff (Cost: **{step2_cost:,} GP**)")
            st.write(f"**Step 3 (Buy Full New Sets):** **{buy_zaff}** Zaff + **{buy_ge}** GE Battlestaff")
            st.write(f"**Total Run Output:** **{total_alchs:,} alchs** | **+{run_profit:,} GP** total cash added | **+{total_craft_staffs * xp:,.1f} Craft XP** + **+{total_alchs * 65:,} Magic XP**")
# === TAB 2: VORKATH GOAL TRACKER (CUSTOM KC/TRIP + FIGHT TIME) ===
with tab2:
    st.subheader("Vorkath Goal & Grind Tracker")
    c1, c2 = st.columns(2)
    with c1:
        goal_gp = st.number_input("Target GP Needed", value=max(1000000, live_bond_price - total_liquid_value), step=500000)
        avg_kill = st.number_input("Avg GP per Kill", value=135000, step=5000)
        kc_per_trip = st.number_input("Kills per Trip (KC/Trip)", value=get_saved_int("vork_kc", 3), min_value=1, step=1)
    with c2:
        avg_fight_sec = st.number_input("Avg Fight Time (Seconds)", value=get_saved_int("vork_sec", 110), min_value=30, step=5)
        bank_travel_sec = st.number_input("Bank & Boat Time per Trip (Seconds)", value=get_saved_int("vork_bank", 45), min_value=10, step=5)

    kills_needed = (goal_gp // max(1, avg_kill)) + 1
    trips_needed = kills_needed / kc_per_trip

    total_seconds = (kills_needed * avg_fight_sec) + (trips_needed * bank_travel_sec)
    total_hours = total_seconds / 3600
    effective_kc_hr = kills_needed / max(0.01, total_hours)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Kills Needed", f"{kills_needed:,} KC")
    m2.metric("Trips Needed", f"{trips_needed:.1f} trips")
    m3.metric("Effective Speed", f"{effective_kc_hr:.1f} KC/hr")
    m4.metric("Realistic Grind Time", f"{total_hours:.1f} hrs")

# === TAB 3: SAPPHIRE RINGS ===
with tab3:
    st.subheader("Sapphire ring & Ring of recoil Tracker")
    c1, c2 = st.columns(2)
    rings_left = c1.number_input("Sapphire ring Remaining in Batch", value=get_saved_int("rings", 0), step=500)
    enchant_recoil = c2.checkbox("Enchant into Ring of recoil", value=True)

    gold = data["2357"]["high"]
    sapph = data["1607"]["high"]
    s_ring = data["1637"]["high"]
    r_ring = data["2550"]["high"]
    cosmic = data["564"]["high"]
    smelt_cost = gold + sapph
    st.caption(f"Live Prices — Gold bar: {gold} GP | Sapphire: {sapph} GP | Cosmic rune: {cosmic} GP")

    if enchant_recoil:
        profit_each = int(r_ring * 0.98) - (smelt_cost + cosmic)
        m1, m2, m3 = st.columns(3)
        m1.metric("Net Profit / Ring of recoil (After 2% Tax)", f"{profit_each:+} GP")
        m2.metric("Total Batch Profit", f"{profit_each * rings_left:,} GP")
        m3.metric("Total XP", f"{rings_left * 50:,} Craft / {rings_left * 17.5:,.0f} Magic")
    else:
        profit_each = int(s_ring * 0.98) - smelt_cost
        m1, m2, m3 = st.columns(3)
        m1.metric("Net Profit / Sapphire ring (After 2% Tax)", f"{profit_each:+} GP")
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

        st.write(f"**Crafting Actions Left:** {int(craft_left // 112.5) + 1:,} Earth battlestaff **OR** {int(craft_left // 50) + 1:,} Sapphire ring")
        st.write(f"**Magic Actions Left:** {int(magic_left // 65) + 1:,} High Alchs **OR** {int(magic_left // 17.5) + 1:,} Ring of recoil enchants")

# === TAB 5: LIVE 30s AUTO-REFRESHING GE ALERTS ===
with tab5:
    st.subheader("Live Auto-Refreshing GE Margin Ticker (30s)")
    c1, c2, c3 = st.columns(3)
    ticker_on = c1.toggle("Auto-Refresh Active (30s)", value=False)
    target_staff_gp = c2.number_input("Battlestaff Alert Target (GP)", value=350, step=10)
    target_recoil_gp = c3.number_input("Ring of recoil Alert Target (GP)", value=200, step=10)

    now_pst = datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%I:%M:%S %p")
    st.caption(f"Last Checked: **{now_pst} PST** | Old school bond: **{live_bond_price:,} GP**")

    orbs_live = {
        "Water battlestaff": water_orb,
        "Earth battlestaff": earth_orb,
        "Fire battlestaff": fire_orb,
        "Air battlestaff": air_orb
    }
    cols = st.columns(5)
    for idx, (staff_name, orb_cost_live) in enumerate(orbs_live.items()):
        prof = 9300 - (plain_staff + orb_cost_live + nature)
        cols[idx].metric(staff_name, f"{prof:+} GP")
        if prof >= target_staff_gp:
            st.success(f"🚨 **BUY NOW!** {staff_name} hit **{prof:+} GP** profit (Target: {target_staff_gp} GP)!")

    recoil_prof = int(data["2550"]["high"] * 0.98) - (data["2357"]["high"] + data["1607"]["high"] + data["564"]["high"])
    cols[4].metric("Ring of recoil", f"{recoil_prof:+} GP")
    if recoil_prof >= target_recoil_gp:
        st.success(f"🚨 **BUY NOW!** Ring of recoil hit **{recoil_prof:+} GP** profit (Target: {target_recoil_gp} GP)!")

    st.query_params.update({
        "cash": str(int(cash_stack)),
        "cushion": str(int(extra_cushion)),
        "plain": str(int(owned_plain)),
        "orbs": str(int(owned_orbs)),
        "finished": str(int(owned_finished)),
        "natures": str(int(owned_natures)),
        "zaff": str(int(zaff_count)),
        "rings": str(int(rings_left)),
        "vork_kc": str(int(kc_per_trip)),
        "vork_sec": str(int(avg_fight_sec)),
        "vork_bank": str(int(bank_travel_sec)),
    })

    if ticker_on:
        time.sleep(30)
        st.rerun()
