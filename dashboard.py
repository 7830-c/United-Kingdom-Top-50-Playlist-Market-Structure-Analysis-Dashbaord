import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import io
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt

# -------------------------------
# Load Cleaned Dataset
# -------------------------------
df = pd.read_csv("uk_top50_clean.csv")
df['date'] = pd.to_datetime(df['date'])
df = df.dropna(subset=['album_type'])
df['date'] = df['date'].dt.date

# -------------------------------
# Dashboard Layout
# -------------------------------
st.set_page_config(page_title="UK Top 50 Playlist Analysis",
                   layout="wide",
                   initial_sidebar_state="expanded")

st.title("🎶 UK Top 50 Playlist Market Structure Dashboard")

# -------------------------------
# Page Controls
# -------------------------------
filtered_df = df.copy()

# -------------------------------
# Navigation Tabs
# -------------------------------
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "KPIs Summary",
    "Artist Dominance",
    "Collaboration",
    "Explicit Content",
    "Album Structure",
    "Track Duration",
    "Raw Data"
])

# -------------------------------
# Tab 1: KPIs Summary
# -------------------------------
with tab1:
    st.subheader("📊 Market Structure KPIs")

    # KPI calculations
    artist_frequency = filtered_df['artist_split'].value_counts().reset_index()
    artist_frequency.columns = ['artist', 'appearances']
    top5_share = artist_frequency.head(5)['appearances'].sum() / len(filtered_df)
    unique_artists = filtered_df['artist_split'].nunique()
    collab_ratio = filtered_df['is_collaboration'].mean() * 100
    explicit_share = filtered_df['is_explicit'].mean() * 100
    album_ratio = filtered_df['album_type'].value_counts(normalize=True) * 100
    content_variety_index = 1 - np.std([
        filtered_df['is_explicit'].mean(),
        filtered_df['is_collaboration'].mean(),
        (filtered_df['album_type'] == 'Single').mean()
    ])

    # KPI cards
    kpis = [
        {"title": "🎤 Artist Concentration Index", "value": f"{top5_share*100:.2f}%", "desc": "Top 5 artists share", "color": "#1f77b4"},
        {"title": "🌍 Unique Artist Count", "value": unique_artists, "desc": "Distinct artists", "color": "#171dcf"},
        {"title": "🤝 Collaboration Ratio", "value": f"{collab_ratio:.2f}%", "desc": "Collaborative tracks", "color": "#2ca02c"},
        {"title": "🚨 Explicit Content Share", "value": f"{explicit_share:.2f}%", "desc": "Explicit tracks", "color": "#cb3f3f"},
        {"title": "💿 Single vs Album Ratio", "value": f"<span style='display:block; font-size:20px; line-height:1.2;'>Singles: {album_ratio.get('Single',0):.2f}% <br> Albums: {album_ratio.get('Album',0):.2f}%</span>", "desc": "Release strategy", "color": "#592789"},
        {"title": "🎨 Content Variety Index", "value": f"{content_variety_index:.3f}", "desc": "Balance across types", "color": "#881766"}
    ]

    cols = st.columns(3, gap="large")
    for i, kpi in enumerate(kpis):
        with cols[i % 3]:
            st.markdown(
                f"""
                <div style='background-color:{kpi["color"]};
                            padding:20px 18px;
                            border-radius:18px;
                            text-align:center;
                            height:200px;
                            width:100%;
                            display:flex;
                            flex-direction:column;
                            justify-content:space-between;
                            box-sizing:border-box;
                            color:white;
                            margin:0 0 22px 0;
                            box-shadow: 0 18px 35px rgba(0,0,0,0.10);'>
                    <div style='flex:1; display:flex; flex-direction:column; justify-content:space-between;'>
                        <div>
                            <h4 style='margin:0 0 12px 0; font-size:19px; font-weight:700; line-height:1.2; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;'>{kpi["title"]}</h4>
                            <h2 style='margin:0 0 12px 0; font-size:34px; font-weight:700; line-height:1.05; word-break:break-word; overflow-wrap:anywhere; max-height:3.2em;'>{kpi["value"]}</h2>
                        </div>
                        <p style='margin:16px 0 0 0; font-size:15px; line-height:1.6; opacity:0.95; overflow:hidden; text-overflow:ellipsis; max-height:4em;'>{kpi["desc"]}</p>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    # Radar chart
    kpi_data = pd.DataFrame({
        "KPI": ["Artist Concentration", "Collaboration", "Explicit Content", "Content Variety"],
        "Value": [top5_share*100, collab_ratio, explicit_share, content_variety_index*100]
    })
    fig = px.line_polar(kpi_data, r="Value", theta="KPI", line_close=True,
                        color_discrete_sequence=["#FF5733"])
    fig.update_traces(fill='toself')
    st.plotly_chart(fig, use_container_width=True)

    # Performance metrics
    avg_popularity = filtered_df['popularity'].mean()
    median_duration = filtered_df['duration_min'].median()
    st.metric("⭐ Average Popularity", f"{avg_popularity:.2f}")
    st.metric("⏱️ Median Track Duration", f"{median_duration:.2f} min")

    # Export KPI summary as PDF
    if st.button("📥 Export KPI Summary as PDF"):
        buffer = io.BytesIO()
        with PdfPages(buffer) as pdf:
            fig, ax = plt.subplots()
            ax.axis('off')
            ax.set_title("KPI Summary", fontsize=16)
            text = f"""
            Artist Concentration Index: {top5_share*100:.2f}%
            Unique Artist Count: {unique_artists}
            Collaboration Ratio: {collab_ratio:.2f}%
            Explicit Content Share: {explicit_share:.2f}%
            Singles vs Albums: {album_ratio.get('Single',0):.2f}% / {album_ratio.get('Album',0):.2f}%
            Content Variety Index: {content_variety_index:.3f}
            """
            ax.text(0.1, 0.5, text, fontsize=12, va='center')
            pdf.savefig(fig)
        st.download_button("📄 Download KPI PDF", buffer.getvalue(), "kpi_summary.pdf")

# -------------------------------
# Tab 2: Artist Dominance
# -------------------------------
with tab2:
    st.subheader("🎤 Artist Dominance & Diversity")
    artist_frequency = filtered_df['artist_split'].value_counts().reset_index()
    artist_frequency.columns = ['artist', 'appearances']

    fig = px.bar(artist_frequency.head(10), x='artist', y='appearances',
                 title="Top 10 Dominating Artists", color='appearances')
    st.plotly_chart(fig, use_container_width=True)

    # Treemap
    fig_treemap = px.treemap(artist_frequency.head(20), path=['artist'], values='appearances',
                             title="Artist Dominance Treemap")
    st.plotly_chart(fig_treemap, use_container_width=True)

# -------------------------------
# Tab 3: Collaboration Network
with tab3:
    st.subheader("🤝 Collaboration Structure")

    collab_ratio = filtered_df['is_collaboration'].mean() * 100
    st.metric("Collaboration Ratio", f"{collab_ratio:.2f}%")

    collab_trend = filtered_df.groupby('date')['is_collaboration'].mean().reset_index()
    collab_trend['is_collaboration'] *= 100
    fig_collab = px.line(collab_trend, x='date', y='is_collaboration',
                         title="Collaboration Trend Over Time", markers=True)
    st.plotly_chart(fig_collab, use_container_width=True)

# -------------------------------
# Tab 4: Explicit Content
# -------------------------------

with tab4:
    st.subheader("🚨 Explicit Content Analysis")

    explicit_ratio = filtered_df['is_explicit'].mean() * 100
    st.metric("Explicit Content Ratio", f"{explicit_ratio:.2f}%")

    # Explicit trend
    explicit_trend = filtered_df.groupby('date')['is_explicit'].mean().reset_index()
    explicit_trend['is_explicit'] *= 100
    fig_explicit = px.line(explicit_trend, x='date', y='is_explicit',
                         title="Explicit Content Trend Over Time", markers=True,
                         labels={'is_explicit': 'explicit (%)'})
    st.plotly_chart(fig_explicit, use_container_width=True)

    
# -------------------------------
# Tab 5: Album Structure
# -------------------------------
with tab5:
    st.subheader("💿 Album Structure & Release Strategy")

    # Album ratio calculation
    album_ratio = filtered_df['album_type'].value_counts(normalize=True) * 100

    # Show ratio values
    st.write("Single vs Album Ratio (%)", album_ratio)

    # Donut chart for singles vs albums
    fig_album = px.pie(values=album_ratio.values,
                       names=album_ratio.index,
                       hole=0.4,
                       title="Singles vs Albums Distribution",
                       color_discrete_sequence=px.colors.sequential.RdBu)
    st.plotly_chart(fig_album, use_container_width=True)

    # Histogram of album sizes
    fig = px.histogram(filtered_df[filtered_df['album_type'] == 'Album'], 
                       x='total_tracks',
                       nbins=15, 
                       title="Distribution of Album Sizes",
                       color_discrete_sequence=["#1f77b4"])
    st.plotly_chart(fig, use_container_width=True)


# -------------------------------
# Tab 6: Track Duration
# -------------------------------
with tab6:
    st.subheader("⏱️ Track Duration & Format")

    # Histogram of track durations
    fig = px.histogram(filtered_df, x='duration_min', nbins=20,
                       title="Distribution of Track Durations",
                       color_discrete_sequence=["#1f77b4"])
    st.plotly_chart(fig, use_container_width=True)

    # Create duration buckets
    filtered_df['duration_bucket'] = pd.cut(filtered_df['duration_min'],
                                   bins=[0, 3, 4, 10],
                                   labels=['Short (<3m)', 'Medium (3–4m)', 'Long (>4m)'])

    # Popularity by duration bucket
    popularity_by_bucket = filtered_df.groupby('duration_bucket')['popularity'].mean().reset_index()

    # Bar chart of popularity vs duration buckets
    fig2 = px.bar(popularity_by_bucket, x='duration_bucket', y='popularity',
                  title="Popularity vs Track Duration Buckets",
                  color='popularity',
                  color_continuous_scale="Viridis")
    st.plotly_chart(fig2, use_container_width=True)

    # Show most common bucket
    bucket_counts = filtered_df['duration_bucket'].value_counts(normalize=True) * 100
    preferred_bucket = bucket_counts.idxmax()
    st.metric("Most Common Track Length Category", preferred_bucket)

    # Donut chart of bucket percentages
    fig3 = px.pie(values=bucket_counts.values,
                  names=bucket_counts.index,
                  hole=0.4,
                  title="Track Duration Distribution (%)",
                  color_discrete_sequence=px.colors.sequential.RdBu)
    st.plotly_chart(fig3, use_container_width=True)

    # Trend line of average track duration over time
    duration_trend = filtered_df.groupby('date')['duration_min'].mean().reset_index()
    fig4 = px.line(duration_trend, x='date', y='duration_min',
                   title="Average Track Duration Over Time",
                   markers=True,
                   color_discrete_sequence=["#2ca02c"])
    st.plotly_chart(fig4, use_container_width=True)


# -------------------------------
# Tab 7: Raw Data
# -------------------------------
with tab7:
    st.subheader("📋 Raw Dataset")

    st.write("Below is the cleaned UK Top 50 dataset used for analysis:")

    # Search/filter box
    search_term = st.text_input("🔍 Search by Artist or Song")

    if search_term:
        # Filter dataset by artist or song containing search term (case-insensitive)
        filtered_table = filtered_df[filtered_df['artist_split'].str.contains(search_term, case=False, na=False) |
                                     filtered_df['song'].str.contains(search_term, case=False, na=False)]
        st.dataframe(filtered_table, use_container_width=True)
        st.write(f"Showing {filtered_table.shape[0]} rows that match your search.")
    else:
        # Show full dataset if no search term
        st.dataframe(filtered_df, use_container_width=True)

    # Option to download dataset
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Dataset as CSV",
        data=csv,
        file_name="uk_top50_clean_filtered.csv",
        mime="text/csv"
    )

    # Show basic dataset info
    st.markdown("### Dataset Overview")
    st.write(f"Total Rows: {filtered_df.shape[0]}")
    st.write(f"Total Columns: {filtered_df.shape[1]}")

    # Column summary
    st.markdown("### Column Summary")
    st.write(filtered_df.describe(include='all'))
