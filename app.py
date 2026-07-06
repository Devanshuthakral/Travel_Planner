import streamlit as st
from ai_engine import (
    generate_travel_plan, 
    get_transport_redirect_url, 
    get_hotel_redirect_url, 
    get_maps_redirect_url
)

st.set_page_config(page_title="AI Travel Planner", layout="wide", page_icon="✈️")

st.title("🤖 Gen AI Personal Travel Planner")
st.caption("Powered by Groq Llama-3 | Smart Dynamic Multi-Transport Deep-Linking")

# --- SIDEBAR COMPARE TRIPS ---
st.sidebar.header("🚀 Portfolio Features")
compare_mode = st.sidebar.checkbox("📊 Enable Compare Trips (Goa 🆚 Manali)")
if compare_mode:
    st.sidebar.markdown("### Destination Matrix")
    st.sidebar.table({
        "Metric": ["Budget", "Weather", "Nightlife"],
        "Goa 🏖️": ["⭐⭐⭐⭐", "⭐⭐⭐", "⭐⭐⭐⭐⭐"],
        "Manali 🏔️": ["⭐⭐⭐", "⭐⭐⭐⭐⭐", "⭐⭐"]
    })

# --- INPUT FORM ---
st.subheader("✨ Configure Your Trip")
col1, col2, col3, col4 = st.columns(4)

with col1:
    destination = st.text_input("Destination", value="Goa", placeholder="e.g., Paris, Shimla, Tokyo")
with col2:
    days = st.number_input("Days", min_value=1, max_value=30, value=5)
with col3:
    budget = st.number_input("Budget (INR)", min_value=0, value=30000)
with col4:
    people = st.number_input("People", min_value=1, value=2)

user_query = st.text_input(
    "💬 Custom Filters & Preferences",
    placeholder="e.g., Prefer trains over flights, pure veg food, budget hotel near station..."
)

if st.button("🔥 Generate Everything Instantly", type="primary"):
    with st.spinner("Groq Engine is processing your request..."):
        try:
            plan = generate_travel_plan(destination, days, budget, people, user_query)
            st.success("🎯 Semantic Intent Parsed Successfully!")
            
            # Budget Allocation
            st.header("💸 Budget Allocation")
            b1, b2, b3, b4, b5 = st.columns(5)
            b1.metric("Transport (All)", f"₹{plan.budget_breakdown.transport}")
            b2.metric("Hotels", f"₹{plan.budget_breakdown.hotel}")
            b3.metric("Food", f"₹{plan.budget_breakdown.food}")
            b4.metric("Sightseeing", f"₹{plan.budget_breakdown.local_sightseeing}")
            b5.metric("Activities", f"₹{plan.budget_breakdown.activities}")
            st.info(f"**Total Cost calculated by AI:** ₹{plan.budget_breakdown.total}")

            st.markdown("---")

            # Dynamic Transport Options (Flights / Trains / Buses)
            st.header("🚌 Travel & Transport Options")
            if plan.transport_options:
                t_cols = st.columns(len(plan.transport_options))
                for idx, transport in enumerate(plan.transport_options):
                    with t_cols[idx]:
                        # Dynamic Icon selection based on type
                        icon = "✈️" if transport.transport_type.lower() == "flight" else ("🚂" if transport.transport_type.lower() == "train" else "🚌")
                        st.subheader(f"{icon} {transport.transport_type}")
                        st.caption(f"Category: {transport.option_type}")
                        st.write(f"**Operator/Class:** {transport.operator_or_airline}")
                        st.write(f"**Est. Price:** ₹{transport.price}")
                        
                        # Generate specific booking URL
                        booking_url = get_transport_redirect_url(transport.transport_type, destination)
                        button_label = f"Book {transport.transport_type} ↗"
                        st.link_button(button_label, booking_url)
            else:
                st.write("No direct transport recommendations found.")

            st.markdown("---")

            # Hotels
            st.header("🏨 Recommended Hotels")
            if plan.hotels:
                h_cols = st.columns(len(plan.hotels))
                for idx, hotel in enumerate(plan.hotels):
                    with h_cols[idx]:
                        st.subheader(f"⭐ {hotel.name}")
                        st.write(f"**Price/Night:** ₹{hotel.price_per_night}")
                        st.write("**Amenities:** " + ", ".join(hotel.amenities))
                        hotel_url = get_hotel_redirect_url(hotel.name, destination)
                        st.link_button("Book on Booking.com ↗", hotel_url)
            else:
                st.write("No hotel recommendations returned.")

            st.markdown("---")

            # Food
            st.header("🍔 Food & Restaurants")
            if plan.food_recommendations:
                food_cols = st.columns(len(plan.food_recommendations))
                for idx, food in enumerate(plan.food_recommendations):
                    with food_cols[idx]:
                        st.subheader(food.name)
                        st.caption(f"{food.food_type} | Rating: {food.rating}")
                        st.write(f"**Avg Cost:** ₹{food.avg_cost_per_person}")
                        maps_url = get_maps_redirect_url(food.name, destination)
                        st.link_button("Open Maps 📍", maps_url)
            else:
                st.write("No food recommendations returned.")

            st.markdown("---")

            # Itinerary
            st.header("📅 Day-Wise Plan")
            for day in plan.itinerary:
                with st.expander(f"🔮 Day {day.day}"):
                    for act in day.activities:
                        st.write(f"- {act}")

        except Exception as e:
            st.error(f"Error parsing JSON from Groq: {e}")