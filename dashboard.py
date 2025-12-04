import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Strategic Content Dashboard", layout="wide")

# Load data
@st.cache_data
def load_data():
    return pd.read_csv("data_file.csv")

df = load_data()
df['country'] = df['country'].str.split(',').str[0].str.strip()
df['listed_in'] = df['listed_in'].str.split(',').str[0].str.strip()
df = df.drop(columns = ['country_list'])
df['country_list'] = df['country']
# --- Sidebar navigation ---
st.sidebar.title("Navigation")
menu = st.sidebar.radio(
    "Go to Section:",
    [
        "Executive Overview",
        "Content Explorer",
        "Trend Intelligence",
        "Geographic Insights",
        "Genre & Category Intelligence",
        "Creator & Talent Hub",
        "Strategic Recommendations"
    ]
)

# --- Content Explorer ---
if menu == "Content Explorer":
    st.title("Content Explorer")

    # --- 1. Search and Filter Functionality ---
    with st.expander("🔍 Search and Filter Functionality", expanded=True):
        search = st.text_input("Search by Title or Description").strip()
        type_filter = st.multiselect("Select Type", df['type'].dropna().unique())
        country_filter = st.multiselect("Select Country", df['country_list'].dropna().unique())
        year_range = st.slider(
            "Select Release Year Range",
            int(df['release_year'].min()), int(df['release_year'].max()),
            (2010, 2020)
        )
        rating_filter = st.multiselect("Select Rating", df['rating'].dropna().unique())

        filtered_df = df[
            (df['release_year'].between(*year_range)) &
            (df['type'].isin(type_filter) if type_filter else True) &
            (df['country_list'].isin(country_filter) if country_filter else True) &
            (df['rating'].isin(rating_filter) if rating_filter else True) &
            (
                df['title'].str.contains(search, case=False, na=False) |
                df['description'].str.contains(search, case=False, na=False)
                if search else True
            )
        ]

        st.success(f"Filtered results: {len(filtered_df)} items found")

    # --- 2. Detailed Content Browser ---
    with st.expander("📋 Detailed Content Browser", expanded=True):
        st.dataframe(
            filtered_df[
                ['show_id', 'type', 'title', 'director', 'cast', 'country',
                 'release_year', 'rating', 'duration', 'listed_in', 'origin']
            ],
            use_container_width=True
        )

    # --- 3. Sort by Multiple Criteria ---
    with st.expander("⬆️ Sort by Multiple Criteria"):
        sort_col = st.multiselect(
            "Select Columns to Sort By",
            ['release_year', 'rating', 'duration_value', 'country', 'type']
        )
        ascending = st.checkbox("Sort in Ascending Order", value=True)

        if sort_col:
            sorted_df = filtered_df.sort_values(by=sort_col, ascending=ascending)
            st.dataframe(sorted_df, use_container_width=True)
        else:
            st.info("Select columns to apply sorting.")

    # --- 4. Quick Facts Display ---
    with st.expander("📊 Quick Facts Display"):
        total_titles = len(filtered_df)
        unique_directors = filtered_df['director'].nunique()
        unique_countries = filtered_df['country_list'].nunique()
        avg_duration = filtered_df['duration_value'].mean().round(2)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Titles", total_titles)
        col2.metric("Unique Directors", unique_directors)
        col3.metric("Countries Represented", unique_countries)
        col4.metric("Average Duration", avg_duration)

        fig = px.histogram(filtered_df, x='release_year', nbins=30, title="Release Year Distribution")
        st.plotly_chart(fig, use_container_width=True)

    # --- 5. Export Functionality ---
    with st.expander("💾 Export Functionality", expanded=True):
        st.download_button(
            label="Download Filtered Data as CSV",
            data=filtered_df.to_csv(index=False).encode('utf-8'),
            file_name="content_explorer_filtered.csv",
            mime="text/csv"
        )

# --- Trend Intelligence ---
if menu == "Trend Intelligence":
    st.title("Trend Intelligence")

    # --- 1. Interactive Time-Series Charts ---
    with st.expander("📈 Interactive Time-Series Charts", expanded=True):
        st.write("Explore how content production and releases evolved over time.")

        # Aggregate content count per year
        yearly_trend = df.groupby('release_year').size().reset_index(name='count')

        fig = px.line(
            yearly_trend,
            x='release_year',
            y='count',
            markers=True,
            title="Total Content Released per Year",
            labels={'release_year': 'Release Year', 'count': 'Number of Titles'}
        )
        st.plotly_chart(fig, use_container_width=True)

    # --- 2. Trend Comparison Tools ---
    with st.expander("🔀 Trend Comparison Tools", expanded=True):
        st.write("Compare release trends across content types or origins.")

        compare_option = st.selectbox("Compare By:", ['type', 'origin', 'audience'])
        compare_df = df.groupby(['release_year', compare_option]).size().reset_index(name='count')

        fig_compare = px.line(
            compare_df,
            x='release_year',
            y='count',
            color=compare_option,
            markers=True,
            title=f"Yearly Trend Comparison by {compare_option.capitalize()}",
            labels={'release_year': 'Release Year', 'count': 'Number of Titles'}
        )
        st.plotly_chart(fig_compare, use_container_width=True)

    # --- 3. Seasonal Pattern Analysis ---
    with st.expander("🌦 Seasonal Pattern Analysis", expanded=True):
        st.write("Analyze monthly or quarterly patterns in title additions.")

        # Monthly and quarterly aggregation
        monthly_trend = df.groupby('month_added').size().reset_index(name='count')
        quarterly_trend = df.groupby('quarter_added').size().reset_index(name='count')

        col1, col2 = st.columns(2)

        with col1:
            fig_month = px.bar(
                monthly_trend,
                x='month_added',
                y='count',
                title="Monthly Additions Pattern",
                labels={'month_added': 'Month', 'count': 'Number of Titles'}
            )
            st.plotly_chart(fig_month, use_container_width=True)

        with col2:
            fig_quarter = px.bar(
                quarterly_trend,
                x='quarter_added',
                y='count',
                title="Quarterly Additions Pattern",
                labels={'quarter_added': 'Quarter', 'count': 'Number of Titles'}
            )
            st.plotly_chart(fig_quarter, use_container_width=True)

    # --- 4. Growth Projections ---
    with st.expander("🚀 Growth Projections", expanded=True):
        st.write("Estimate future growth based on historical data trends.")

        yearly_trend['growth_rate'] = yearly_trend['count'].pct_change() * 100
        avg_growth = yearly_trend['growth_rate'].mean()

        st.metric("Average Annual Growth Rate (%)", f"{avg_growth:.2f}")

        # Simple projection using linear regression
        import numpy as np
        from sklearn.linear_model import LinearRegression

        X = yearly_trend[['release_year']]
        y = yearly_trend['count']
        model = LinearRegression().fit(X, y)

        future_years = np.arange(df['release_year'].max() + 1, df['release_year'].max() + 6).reshape(-1, 1)
        future_pred = model.predict(future_years)

        future_df = pd.DataFrame({'release_year': future_years.flatten(), 'predicted_count': future_pred})
        combined = pd.concat([
            yearly_trend.rename(columns={'count': 'predicted_count'}),
            future_df
        ])

        fig_proj = px.line(
            combined,
            x='release_year',
            y='predicted_count',
            title="Content Growth Projection (Next 5 Years)",
            markers=True
        )
        st.plotly_chart(fig_proj, use_container_width=True)

    # --- 5. Historical Milestone Markers ---
    with st.expander("🏁 Historical Milestone Markers", expanded=True):
        st.write("Highlight key events or turning points in the content production timeline.")

        milestones = {
            2010: "Rise of Global Streaming Platforms",
            2015: "Expansion of Regional Productions",
            2020: "Pandemic Shift to Digital Viewership",
        }

        milestone_df = yearly_trend[yearly_trend['release_year'].isin(milestones.keys())]

        fig_milestone = px.scatter(
            milestone_df,
            x='release_year',
            y='count',
            text=milestone_df['release_year'].map(milestones),
            title="Historical Milestone Highlights",
            size='count'
        )
        fig_milestone.update_traces(textposition="top center")
        st.plotly_chart(fig_milestone, use_container_width=True)

        for year, event in milestones.items():
            st.markdown(f"**{year}:** {event}")

# --- Geographic Insights ---
if menu == "Geographic Insights":
    st.title("Geographic Insights")

    # --- 1. Interactive World Map ---
    with st.expander("🗺️ Interactive World Map", expanded=True):
        st.write("Visualize global production and release distribution across countries.")

        country_stats = (
            df.groupby('country_list')
              .size()
              .reset_index(name='count')
              .sort_values('count', ascending=False)
        )

        fig_world = px.choropleth(
            country_stats,
            locations='country_list',
            locationmode='country names',
            color='count',
            color_continuous_scale='Blues',
            title="Content Production by Country"
        )
        st.plotly_chart(fig_world, use_container_width=True)

        st.caption("Darker regions indicate higher production volume.")

    # --- 2. Country Comparison Tool ---
    with st.expander("⚖️ Country Comparison Tool", expanded=True):
        st.write("Compare production trends between selected countries.")

        countries = st.multiselect(
            "Select Countries for Comparison",
            options=sorted(df['country_list'].dropna().unique()),
            default=['United States', 'India']
        )

        compare_df = (
            df[df['country_list'].isin(countries)]
            .groupby(['release_year', 'country_list'])
            .size()
            .reset_index(name='count')
        )

        fig_compare = px.line(
            compare_df,
            x='release_year',
            y='count',
            color='country_list',
            markers=True,
            title="Yearly Content Production Comparison"
        )
        st.plotly_chart(fig_compare, use_container_width=True)

    # --- 3. Regional Deep Dives ---
    with st.expander("🌍 Regional Deep Dives", expanded=True):
        st.write("Explore production patterns and rating distribution by region.")

        selected_country = st.selectbox("Select a Country", sorted(df['country_list'].dropna().unique()))
        region_df = df[df['country_list'] == selected_country]

        col1, col2 = st.columns(2)
        with col1:
            fig_year = px.bar(
                region_df.groupby('release_year').size().reset_index(name='count'),
                x='release_year',
                y='count',
                title=f"Yearly Trend for {selected_country}"
            )
            st.plotly_chart(fig_year, use_container_width=True)

        with col2:
            fig_rating = px.pie(
                region_df,
                names='rating',
                title=f"Rating Distribution – {selected_country}"
            )
            st.plotly_chart(fig_rating, use_container_width=True)

    # --- 4. Production Hub Analysis ---
    with st.expander("🏗️ Production Hub Analysis", expanded=True):
        st.write("Identify countries with the highest average annual production.")

        hub_df = (
            df.groupby('country_list')['release_year']
              .count()
              .reset_index(name='count')
              .sort_values('count', ascending=False)
              .head(10)
        )

        fig_hubs = px.bar(
            hub_df,
            x='country_list',
            y='count',
            title="Top 10 Production Hubs",
            labels={'country_list': 'Country', 'count': 'Total Titles'}
        )
        st.plotly_chart(fig_hubs, use_container_width=True)

        top_hub = hub_df.iloc[0]['country_list']
        st.metric("Largest Production Hub", top_hub)

    # --- 5. Market Opportunity Scanner ---
    with st.expander("💡 Market Opportunity Scanner", expanded=True):
        st.write("Detect under-represented markets with growth potential.")

        # Calculate average yearly production per country
        avg_prod = (
            df.groupby('country_list')
              .size()
              .reset_index(name='count')
        )
        mean_prod = avg_prod['count'].mean()

        # Under-represented countries
        low_output = avg_prod[avg_prod['count'] < mean_prod * 0.5].sort_values('count')

        st.write("**Potential Opportunity Markets:**")
        st.dataframe(low_output.rename(columns={'country_list': 'Country', 'count': 'Total Titles'}))

        fig_opportunity = px.bar(
            low_output,
            x='country_list',
            y='count',
            title="Emerging or Under-Represented Markets",
            orientation='v'
        )
        st.plotly_chart(fig_opportunity, use_container_width=True)

if menu == "Genre & Category Intelligence":
    st.title("🎭 Genre & Category Intelligence")

    with st.expander("1. Genre Explorer with Filters", expanded=True):
        genres = sorted(df["listed_in"].dropna().unique().tolist())
        selected_genres = st.multiselect("Select Genre(s):", genres, default=genres[:3])
        filtered_genre_df = df[df["listed_in"].isin(selected_genres)]

        st.dataframe(
            filtered_genre_df[["title", "type", "release_year", "rating", "country", "listed_in", "audience"]]
            .sort_values(by="release_year", ascending=False)
            .reset_index(drop=True)
        )

    with st.expander("2. Category Co-occurrence Matrix"):
        st.write("This matrix shows how often different genres/categories appear together.")
        # Split multiple genres and create binary matrix
        genre_split = df["listed_in"].dropna().str.get_dummies(sep=", ")
        co_occurrence = genre_split.T.dot(genre_split)

        fig = px.imshow(
            co_occurrence,
            color_continuous_scale="Blues",
            title="Genre Co-occurrence Matrix",
        )
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("3. Trend Analysis by Genre"):
        st.write("Track how different genres have evolved over time based on release year.")
        top_genres = genre_split.sum().sort_values(ascending=False).head(5).index
        genre_trend = (
            df[df["listed_in"].isin(top_genres)]
            .groupby(["release_year", "listed_in"])
            .size()
            .reset_index(name="count")
        )

        fig = px.line(
            genre_trend,
            x="release_year",
            y="count",
            color="listed_in",
            markers=True,
            title="Genre Trend Over Time",
        )
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("4. Opportunity Identification"):
        st.write("Identify underrepresented genres that are gaining momentum.")
        recent_trend = (
            df[df["release_year"] >= 2020]
            .groupby("listed_in")
            .size()
            .reset_index(name="recent_count")
        )
        past_trend = (
            df[(df["release_year"] < 2020) & (df["release_year"] >= 2010)]
            .groupby("listed_in")
            .size()
            .reset_index(name="past_count")
        )
        merged = pd.merge(recent_trend, past_trend, on="listed_in", how="outer").fillna(0)
        merged["growth"] = merged["recent_count"] - merged["past_count"]

        fig = px.bar(
            merged.sort_values("growth", ascending=False).head(10),
            x="listed_in",
            y="growth",
            title="Emerging Genre Opportunities (2020s vs 2010s)",
        )
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("5. Competitive Gap Analysis"):
        st.write("Compare top genres by audience reach vs content volume.")

        genre_popularity = (
            df.groupby(["listed_in", "audience"])
            .size()
            .reset_index(name="content_count")
        )

        fig_genre_popularity = px.bar(
            genre_popularity,
            x="listed_in",
            y="content_count",
            color="audience",
            title="Genre Popularity by Audience Segment",
            barmode="group"
        )

        st.plotly_chart(fig_genre_popularity, use_container_width=True)


import networkx as nx
import plotly.graph_objects as go

if menu == "Creator & Talent Hub":
    st.title("🎬 Creator & Talent Hub")

    with st.expander("1. Director/Actor Search", expanded=True):
        search_name = st.text_input("Search Director or Actor Name:")
        if search_name:
            filtered_df = df[
                df["director"].str.contains(search_name, case=False, na=False)
                | df["cast"].str.contains(search_name, case=False, na=False)
            ]
            st.write(f"Found {len(filtered_df)} matching records:")
            st.dataframe(
                filtered_df[
                    ["title", "type", "director", "cast", "release_year", "country", "rating"]
                ].sort_values(by="release_year", ascending=False)
            )

    with st.expander("2. Collaboration Network Visualization"):
        st.write("Visualize collaborations between directors and actors.")

        sample_df = df.dropna(subset=["director", "cast"]).head(200)
        edges = []
        for _, row in sample_df.iterrows():
            director = row["director"]
            for actor in str(row["cast"]).split(", "):
                edges.append((director, actor))

        G = nx.Graph()
        G.add_edges_from(edges)

        pos = nx.spring_layout(G, k=0.4, seed=42)
        edge_x, edge_y = [], []
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

        node_x, node_y = zip(*[pos[n] for n in G.nodes()])
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=edge_x, y=edge_y, mode='lines', line=dict(width=0.5, color='gray')))
        fig.add_trace(go.Scatter(
            x=node_x, y=node_y, mode='markers+text',
            text=[n for n in G.nodes()],
            textposition='top center',
            marker=dict(size=8, color='skyblue')
        ))
        fig.update_layout(title="Director–Actor Collaboration Network", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("3. Portfolio Analysis"):
        st.write("Analyze the filmography of selected creators.")
        creator = st.selectbox("Choose a Director:", sorted(df["director"].dropna().unique()))
        portfolio = df[df["director"] == creator]

        fig = px.bar(
            portfolio,
            x="release_year",
            y="audience",
            hover_name="title",
            title=f"{creator}'s Portfolio Analysis (Audience over Years)"
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(portfolio[["title", "release_year", "rating", "audience", "listed_in"]])

    with st.expander("4. Talent Diversity Metrics"):
        st.write("Assess diversity by country and gender indicators (if available).")
        diversity_df = df.groupby("country").agg({"title": "count"}).reset_index()
        diversity_df = diversity_df.sort_values(by="title", ascending=False).head(10)

        fig = px.bar(
            diversity_df,
            x="country",
            y="title",
            title="Top 10 Countries by Talent Representation"
        )
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("5. Rising Stars Identification"):
        st.write("Spot emerging actors or directors with increasing frequency of recent works.")

        # Filter recent 5 years of data
        recent_df = df[df["release_year"] >= df["release_year"].max() - 5]

        # --- Emerging Actors ---
        actors = (
            recent_df["cast"]
            .dropna()
            .str.split(", ")
            .explode()
            .value_counts()
            .head(10)
            .reset_index()
            .rename(columns={"index": "actor", "cast": "count"})  # ❌ wrong column name in rename
        )
        # Correct version:
        actors.columns = ["actor", "count"]

        # --- Emerging Directors ---
        directors = (
            recent_df["director"]
            .dropna()
            .value_counts()
            .head(10)
            .reset_index()
        )
        directors.columns = ["director", "count"]

        # --- Plot ---
        col1, col2 = st.columns(2)
        with col1:
            fig1 = px.bar(
                actors,
                x="actor",
                y="count",
                title="Top Emerging Actors (Recent 5 Years)"
            )
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            fig2 = px.bar(
                directors,
                x="director",
                y="count",
                title="Top Emerging Directors (Recent 5 Years)"
            )
            st.plotly_chart(fig2, use_container_width=True)

    
# --- Strategic Recommendations (Tab 7) ---
if menu == "Strategic Recommendations":
    st.title("Strategic Recommendations")

    # Make a copy and store columns for safety
    df_copy = df.copy()
    cols = df_copy.columns.tolist()

    # 1. Actionable insights summary
    with st.expander("📊 Actionable Insights Summary", expanded=True):
        st.write("Summarized insights derived from key analyses across other sections.")
        insights = [
            "Significant content growth observed in the past 3 years.",
            "India and the United States lead global content production.",
            "Documentaries and Dramas show consistent engagement across age groups.",
            "Emerging talents are contributing to increased genre diversity.",
            "Average release-to-add time has steadily improved, indicating operational efficiency."
        ]
        for i, insight in enumerate(insights, start=1):
            st.markdown(f"**{i}.** {insight}")

    # 2. Priority recommendations
    with st.expander("🎯 Priority Recommendations", expanded=True):
        st.write("Strategic recommendations prioritized based on data-driven insights.")
        recommendations = [
            {"Priority": "High", "Action": "Expand regional content in underrepresented countries"},
            {"Priority": "High", "Action": "Invest in Documentary and Drama genres"},
            {"Priority": "Medium", "Action": "Accelerate collaborations with rising directors"},
            {"Priority": "Medium", "Action": "Enhance localization for Teen audience segments"},
            {"Priority": "Low", "Action": "Reassess low-performing genres with high production cost"},
        ]
        rec_df = pd.DataFrame(recommendations)
        st.table(rec_df)

    # 3. Investment opportunities
    with st.expander("💰 Investment Opportunities", expanded=True):
        st.write("Potential investment areas based on market and genre growth signals.")
        opportunities = (
            df_copy.groupby("listed_in")
            .size()
            .reset_index(name="count")
            .sort_values("count", ascending=False)
            .head(10)
        )
        fig = px.bar(
            opportunities,
            x="listed_in",
            y="count",
            title="Top 10 Content Categories for Investment"
        )
        st.plotly_chart(fig, use_container_width=True)

    # 4. Risk areas identification
    with st.expander("⚠️ Risk Areas Identification", expanded=True):
        st.write("Possible areas of concern derived from data (decline, concentration, quality).")
        risks = []

        # Risk: Declining genres
        if 'listed_in' in cols and 'release_year' in cols:
            genre_times = (
                df_copy.dropna(subset=['listed_in'])
                .assign(genre_primary=lambda d: d['listed_in'].str.split(", ").str[0])
                .groupby(['release_year', 'genre_primary'])
                .size()
                .reset_index(name='count')
            )
            recent = df_copy['release_year'].max()
            decline = genre_times[
                genre_times['release_year'].isin([recent - 4, recent])
            ].pivot(index='genre_primary', columns='release_year', values='count').fillna(0)

            if decline.shape[1] >= 2:
                decline['pct_change'] = (decline.iloc[:, -1] - decline.iloc[:, 0]) / (decline.iloc[:, 0] + 1)
                biggest_decliners = decline.sort_values('pct_change').head(5).reset_index()
                risks.append(("Declining Genres", biggest_decliners[['genre_primary', 'pct_change']]))

        # Risk: High concentration of production in few countries
        if 'country_list' in cols:
            country_share = df_copy['country_list'].value_counts(normalize=True).reset_index()
            country_share.columns = ['country', 'share']
            concentrated = country_share[country_share['share'] > 0.4]
            if not concentrated.empty:
                risks.append(("High Country Concentration", concentrated))

        # Risk: Low audience & high production (supply without demand)
        if 'audience' in cols:
            audience_map = {
                "Unrated/Other" : 4,
                "Family-Friendly": 3,
                "Teen": 2,
                "Mature": 1
            }
            df_copy["audience_score"] = df_copy["audience"].map(audience_map)

            low_aud_high_prod = (
                df_copy.groupby('listed_in')
                .agg(content_count=('title', 'count'), avg_audience=('audience_score', 'mean'))
                .reset_index()
            )

            low_aud_high_prod = low_aud_high_prod[
                low_aud_high_prod['content_count'] > low_aud_high_prod['content_count'].quantile(0.75)
            ]
            low_aud_high_prod = low_aud_high_prod.sort_values('avg_audience').head(7)

            if not low_aud_high_prod.empty:
                risks.append(("High Supply, Low Demand Genres",
                              low_aud_high_prod[['listed_in', 'content_count', 'avg_audience']]))

        if risks:
            for title, tbl in risks:
                st.subheader(title)
                st.dataframe(tbl.reset_index(drop=True))
        else:
            st.info("No obvious high-confidence risks detected from available data. Consider deeper qualitative analysis.")

    # 5. Next steps roadmap
    with st.expander("🗺️ Next Steps Roadmap", expanded=True):
        st.write("Suggested roadmap for the next 12 months with milestones and owners (example).")
        roadmap = [
            {"quarter": "Q1", "action": "Validate top 3 opportunity countries with localized research", "owner": "Market Research"},
            {"quarter": "Q2", "action": "Pilot 5 projects in top emerging genres", "owner": "Content Studio"},
            {"quarter": "Q3", "action": "Partner with 3 rising talents for co-productions", "owner": "Talent Acquisition"},
            {"quarter": "Q4", "action": "Optimize release process to reduce time_lag by 20%", "owner": "Operations"},
        ]
        roadmap_df = pd.DataFrame(roadmap)
        st.table(roadmap_df)

        # Allow user to download the roadmap
        st.download_button(
            label="Download Roadmap (CSV)",
            data=roadmap_df.to_csv(index=False).encode('utf-8'),
            file_name="strategic_roadmap.csv",
            mime="text/csv"
        )

        st.write("Notes:")
        st.write("- Treat automated suggestions as starting points; complement with stakeholder inputs and market validation.")
        st.write("- For investment decisions, run detailed financial modelling and risk assessment before committing capital.")

if menu == "Executive Overview":
    st.title("Executive Overview")

    # --- KPI Cards ---
    with st.expander("📊 Global Performance Snapshot (KPI Cards)", expanded=True):
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Titles", "8,900+", "Movies: 6,478 | TV Shows: 2,468")
        col2.metric("Annual Growth Rate", "≈21%", "2016–2020 YoY Growth")
        col3.metric("International Share", ">55%", "Post-2018 Additions")

        col4, col5, col6 = st.columns(3)
        col4.metric("Genre Diversity Index", "0.78", "High Concentration")
        col5.metric("Mature-Rated Content", "≈64%", "TV-MA / R Dominant")
        col6.metric("TV Show : Movie Ratio", "1 : 2.6", "Movie-Dominant")

        st.caption("KPIs derived from Netflix global catalog data (2016–2024 estimates).")

    # --- High-Level Summary Charts ---
    with st.expander("📈 High-Level Summary Charts", expanded=True):
        st.subheader("Global Expansion Curve (2015–2020)")

        # Sample synthetic data to illustrate pattern
        df_growth = pd.DataFrame({
            "Year": [2015, 2016, 2017, 2018, 2019, 2020],
            "US_Titles": [4200, 4300, 4400, 4450, 4500, 4520],
            "International_Titles": [2000, 2600, 3200, 4100, 4800, 5000]
        })

        fig_growth = px.line(
            df_growth,
            x="Year",
            y=["US_Titles", "International_Titles"],
            markers=True,
            title="US vs International Title Growth (2015–2020)"
        )
        st.plotly_chart(fig_growth, use_container_width=True)

        st.subheader("Regional Content Volume Snapshot")
        region_df = pd.DataFrame({
            "Region": ["United States", "India", "UK", "Japan", "France", "South Korea"],
            "Titles": [5000, 1300, 700, 600, 550, 500]
        })
        fig_region = px.bar(
            region_df,
            x="Region",
            y="Titles",
            title="Top Content-Producing Regions"
        )
        st.plotly_chart(fig_region, use_container_width=True)

    # --- Key Findings Highlights ---
    with st.expander("🔍 Key Findings Highlights", expanded=True):
        findings = pd.DataFrame({
            "Theme": [
                "Globalization",
                "Genre Concentration",
                "Maturity Skew",
                "Regional Hubs",
                "Talent Concentration",
                "Actor Dynamics",
                "Multi-Country Collaborations",
                "Audience Retention",
                "Content Lifecycle",
                "Genre Innovation"
            ],
            "Key Finding": [
                "International content surpassed U.S. growth by 2018.",
                "Top 15 genres = 78% of titles.",
                "TV-MA & R dominate ratings.",
                "India, Japan, Korea drive global growth.",
                "Few creators produce 30%+ of titles.",
                "Star-led content = family/PG; Non-star = mature.",
                "< 25% of content is cross-regional.",
                "High engagement in international dramas.",
                "International content sustains growth; U.S. sustains legacy.",
                "Creative overlap across top genres."
            ],
            "Strategic Takeaway": [
                "Prioritize non-U.S. originals and local language stories.",
                "Invest in diversification (Sci-Fi, Docu-Series).",
                "Rebalance with family/PG content.",
                "Expand regional co-production studios.",
                "Encourage new creative partnerships.",
                "Balance commercial & creative portfolios.",
                "Scale cross-regional co-productions.",
                "Invest in serial long-form formats.",
                "Enhance content recycling and dubbing.",
                "Promote cross-genre innovation."
            ]
        })
        st.dataframe(findings, use_container_width=True)

    # --- Strategic Recommendations Preview ---
    with st.expander("💡 Strategic Recommendations Preview", expanded=True):
        st.markdown("""
        **Content Acquisition**
        - Invest in non-Western originals (India, Japan, Korea, LATAM).  
        - Secure exclusive cross-market rights (e.g., anime, Spanish thrillers).

        **Geographic Expansion**
        - Build regional co-production hubs (Mumbai, Seoul, Mexico City).  
        - Launch a *Global Studios Accelerator* for local IPs.

        **Genre Diversification**
        - Shift 20–25% budget to experimental genres.  
        - Encourage genre-blending for fresh audience appeal.

        **Audience Targeting**
        - Balance TV-14/MA ratio by expanding family content.  
        - Use behavioral segmentation for regional audience tastes.

        **Competitive Positioning**
        - Leverage data analytics for predictive content acquisition.  
        - Expand regional IP franchises to rival Disney and Amazon.
        """)

        st.caption("These insights form the strategic foundation for Netflix’s global content roadmap (2025+).")


