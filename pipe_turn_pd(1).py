import streamlit as st
import math



# ==============================
# Core function (原始計算邏輯)
# ==============================


import streamlit as st
import math

# ==============================
# Core function (修正後的計算邏輯)
# ==============================
def straightpipe_pd_approximation(pipe_dia, pipe_L, flow_rate, T_in, fluid_TYPE='PG25', T_sat=100):
    # 這裡加上預設值 fluid_TYPE='PG25' 和 T_sat=100，避免參數漏傳報錯
    
    if fluid_TYPE == 'PG25':
        # Viscocity
        mu_liq = 1.44657e-6*T_in**2 - 0.000178*T_in + 0.0060857    # Pa·s
        # Density
        rho_liq = -0.002862487*T_in**2 - 0.290577*T_in + 1036.8704  # kg/m3
        # Capacity
        cp_liq = -0.013209494*T_in**2 + 3.1413829*T_in + 4010.774   # J/kg-K
        # Conductivity
        k_liq = -5.92621e-6*T_in**2 + 0.0013567*T_in + 0.4315547    # J/kg-K

    Pr = (cp_liq * mu_liq) / k_liq

    # ===== Unit Conversion =====
    D = pipe_dia / 1000        # m
    L = pipe_L / 1000          # m
    Q = flow_rate / 60000      # m3/s (LPM → m3/s)

    A = math.pi * (D / 2) ** 2
    V = Q / A

    # ===== Dimensionless Numbers =====
    Re = (rho_liq * V * D) / mu_liq

    # ===== Flow Regime =====
    if Re < 2300:
        flow_regime = 'Laminar (層流)'
        f = 64 / Re
    elif 2300 <= Re <= 4000:
        flow_regime = 'Transitional (過渡流)'
        f_2300 = 64 / 2300
        f_4000 = 0.3164 * 4000 ** -0.25 
        # 線性插值計算摩擦係數
        f = f_2300 + (f_4000 - f_2300) * (Re - 2300) / (4000 - 2300)
    else:
        flow_regime = 'Turbulent (湍流)'
        f = 0.3164 * Re ** -0.25

    # ===== Pressure Drop =====
    delta_P = f * (L / D) * (rho_liq * V ** 2) / 2

    return {
        'Reynolds_Number': Re,
        'Flow_Regime': flow_regime,
        'Friction_Factor': f,
        'Pressure_Drop_Pa': delta_P,
        'Velocity_mps': V,
        'Prandtl_Number': Pr
    }

# ==============================
# Streamlit UI
# ==============================
st.set_page_config(page_title="管路壓降計算工具", layout="centered")

st.title("Straight Pipe Pressure Drop Approximation")
st.caption("PG25 fluid｜Darcy–Weisbach｜Laminar / Turbulent")

st.divider()

# 使用 columns 讓輸入介面更整齊
col_in1, col_in2 = st.columns(2)

with col_in1:
    pipe_dia = st.number_input("Pipe Inner Diameter (mm)", min_value=0.1, value=6.0, format="%.2f")
    pipe_L = st.number_input("Pipe Length (mm)", min_value=1.0, value=200.0, format="%.1f")

with col_in2:
    flow_rate = st.number_input("Flow Rate (LPM)", min_value=0.01, value=2.0, format="%.2f")
    # 將變數名稱統一為 T_in 以對應函數，並標註為攝氏度
    T_in = st.number_input("Fluid Temperature (°C)", min_value=-20.0, max_value=100.0, value=40.0)

st.divider()

# -------- Calculation --------
if st.button("Calculate Pressure Drop", type="primary"):
    # 呼叫函數，傳入正確數量的參數
    result = straightpipe_pd_approximation(
        pipe_dia=pipe_dia, 
        pipe_L=pipe_L, 
        flow_rate=flow_rate, 
        T_in=T_in,
        fluid_TYPE='PG25',
        T_sat=100 # 這裡給予預設飽和溫度
    )

    st.subheader("Results")
    c1, c2, c3 = st.columns(3)
    
    with c1:
        st.metric("Pressure Drop", f"{result['Pressure_Drop_Pa']:.1f} Pa")
    with c2:
        st.metric("Reynolds Number", f"{int(result['Reynolds_Number'])}")
    with c3:
        st.metric("Velocity", f"{result['Velocity_mps']:.2f} m/s")

    st.info(f"當前流態：**{result['Flow_Regime']}**")

    with st.expander("詳細物理參數 (Additional Details)"):
        st.write(f"摩擦係數 (Friction Factor): `{result['Friction_Factor']:.4f}`")
        st.write(f"普朗特數 (Prandtl Number): `{result['Prandtl_Number']:.3f}`")