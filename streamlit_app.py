
import streamlit as st
import pandas as pd
import altair as alt

# Page config
st.set_page_config(
    page_title="GitHub Topics Explorer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    div[data-testid="stMetricValue"] {
        font-size: 24px;
    }
    div[data-testid="stMetricDelta"] div {
        font-size: 16px;
    }
    .stTabs [data-baseweb="tab-list"] {
                # Visualization 2: Bar chart
        st.subheader("Topic Comparison")
        bar_chart = alt.Chart(combined_df).mark_bar().encode(
            x=alt.X('Topic:N', title='Topics'),
            y=alt.Y('sum(Stars):Q', title='Total Stars'),
            color=alt.Color('Topic:N', scale=alt.Scale(range=colors[:num_topics])),
            tooltip=[
                alt.Tooltip('Topic:N', title='Topic'),
                alt.Tooltip('sum(Stars):Q', title='Total Stars', format=','),
                alt.Tooltip('sum(Forks):Q', title='Total Forks', format=',')
            ]
        ).properties(
            width=700,
            height=400,
            title='Total Stars and Forks by Topic'
        )
        
        st.altair_chart(bar_chart, use_container_width=True)
    .stTabs [data-baseweb="tab"] {
        padding-right: 4px;
        padding-left: 4px;
    }
    .stDataFrame {
        padding: 1rem;
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# Load the dataset
df = pd.read_csv('GitHub_topics_detailed.csv')

# Helper: Get top N topics by column
def get_top_n(df, col, n=5):
    return df.sort_values(by=col, ascending=False).head(n)

# Helper: Get most forked repo
def get_most_forked(df):
    return df.loc[df['Forks'].idxmax()]

# Helper: Analyze repository descriptions
def analyze_descriptions(df):
    descriptions = ' '.join(df['Description'].fillna('').astype(str))
    words = descriptions.lower().split()
    word_freq = pd.Series(words).value_counts().head(10)
    return word_freq

# Helper: Calculate popularity score
def calculate_popularity_score(stars, forks):
    # Normalize and combine stars and forks with weighted average
    max_stars = df['Stars'].max()
    max_forks = df['Forks'].max()
    normalized_stars = stars / max_stars
    normalized_forks = forks / max_forks
    return (0.7 * normalized_stars + 0.3 * normalized_forks) * 100

# Helper: Generate correlation matrix
def generate_correlation_matrix(df):
    numeric_cols = ['Stars', 'Forks']
    corr_matrix = df[numeric_cols].corr()
    return corr_matrix

# Helper: Export charts as images
def get_chart_image(chart):
    return chart.to_json()

# Sidebar header and navigation
st.sidebar.markdown('# 🚀 Navigation')
st.sidebar.markdown('---')
view_mode = st.sidebar.radio("📊 View Mode", ("Single Topic", "Compare Topics", "All Rank"))

# Sidebar: Filters and Settings
st.sidebar.markdown('## ⚙️ Settings')
top_n = st.sidebar.slider("📈 Show Top N Topics", min_value=3, max_value=15, value=5)

# Advanced Filters
st.sidebar.markdown('## 📊 Advanced Filters')
min_stars = st.sidebar.number_input("Minimum Stars", min_value=0, value=0)
max_stars = st.sidebar.number_input("Maximum Stars", min_value=0, value=int(df['Stars'].max()))
min_forks = st.sidebar.number_input("Minimum Forks", min_value=0, value=0)
max_forks = st.sidebar.number_input("Maximum Forks", min_value=0, value=int(df['Forks'].max()))

# GitHub link and credits
st.sidebar.markdown('---')
st.sidebar.markdown("""
    <div style='text-align: center'>
        <a href='https://github.com' target='_blank'>
            <img src='https://github.githubassets.com/images/modules/logos_page/GitHub-Mark.png' width='32'>
        </a>
        <p style='font-size: 0.8em; color: #888;'>Powered by GitHub Data</p>
    </div>
""", unsafe_allow_html=True)

if view_mode == "Single Topic":
    # Single topic selection
    selected_topic = st.sidebar.selectbox('Select a topic', df['Topics'].unique())
    filtered_df = df[df['Topics'] == selected_topic]
    
    # Search bar at the top
    st.markdown("""
        <style>
        .search-container {
            margin-bottom: 1rem;
        }
        </style>
    """, unsafe_allow_html=True)
    
    search_query = st.text_input("🔍 Search repositories by name or description", key="search_repos")
    
    # Filter dataframe based on search query if provided
    if search_query:
        filtered_df = filtered_df[
            filtered_df['Popular_Repository'].str.contains(search_query, case=False, na=False) |
            filtered_df['Description'].str.contains(search_query, case=False, na=False)
        ]
    
    # Header with stats
    st.markdown(f"""
        <h1 style='text-align: center; color: #0066cc; margin-bottom: 2rem;'>
            🔍 Exploring: {selected_topic}
        </h1>
    """, unsafe_allow_html=True)

    # Quick stats
    if not filtered_df.empty:
        col1, col2, col3, col4 = st.columns(4)
        total_stars = filtered_df['Stars'].sum()
        total_forks = filtered_df['Forks'].sum()
        avg_stars = int(total_stars / len(filtered_df))
        avg_forks = int(total_forks / len(filtered_df))
        
        col1.metric("📊 Total Stars", f"{total_stars:,}")
        col2.metric("🍴 Total Forks", f"{total_forks:,}")
        col3.metric("⭐ Avg Stars", f"{avg_stars:,}")
        col4.metric("🔄 Avg Forks", f"{avg_forks:,}")
    if not filtered_df.empty:
        row = filtered_df.iloc[0]
        with st.container():
            st.subheader("Most Popular Repo:")
            # Popular repo link
            st.markdown(f"[{row['Popular_Repository']}]({row['PR_URL']})", unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                st.caption("Description")
                st.write(row['Description'])
            with col2:
                st.caption("Top Repo Owner")
                st.write(f"[{row['PR_Username']}](https://github.com/{row['PR_Username']})")
            st.metric(label="Stars", value=f"{row['Stars']:,}")
            st.metric(label="Forks", value=f"{row['Forks']:,}")
            # Topic URL
            st.markdown(f"**Topic URL:** [Visit Topic]({row['Topic_URL']})")

    # Create tabs for better organization
    tab1, tab2, tab3 = st.tabs(["📊 Overview", "📈 Visualizations", "📑 Data"])
    
    with tab1:
        st.markdown("### 📊 Repository Details")
        with st.expander("🎯 Most Popular Repository", expanded=True):
            if not filtered_df.empty:
                row = filtered_df.iloc[0]
                col1, col2 = st.columns([2,1])
                with col1:
                    st.markdown(f"""
                        #### [{row['Popular_Repository']}]({row['PR_URL']})
                        {row['Description']}
                        
                        **Owner:** [{row['PR_Username']}](https://github.com/{row['PR_Username']})
                    """)
                with col2:
                    st.metric("⭐ Stars", f"{row['Stars']:,}")
                    st.metric("🍴 Forks", f"{row['Forks']:,}")

    # Create visualizations
    bubble_chart = alt.Chart(filtered_df).mark_circle().encode(
        x=alt.X('Stars:Q', title='Stars', axis=alt.Axis(format=',d')),
        y=alt.Y('Forks:Q', title='Forks', axis=alt.Axis(format=',d')),
        size='Stars:Q',
        color=alt.value('#1f77b4'),
        tooltip=[
            alt.Tooltip('Popular_Repository', title='Repository'),
            alt.Tooltip('Stars:Q', format=',d'),
            alt.Tooltip('Forks:Q', format=',d'),
            alt.Tooltip('Description', title='Description')
        ]
    ).properties(
        title='Stars vs Forks Distribution',
        width=600,
        height=400
    ).interactive()

    # Top repositories lollipop chart
    lollipop_chart = alt.Chart(filtered_df).mark_point(filled=True, size=100).encode(
        y=alt.Y('Popular_Repository:N', sort='-x', title='Repository'),
        x=alt.X('Stars:Q', title='Stars', axis=alt.Axis(format=',d')),
        color=alt.Color('Popular_Repository:N', legend=None),
        tooltip=[
            alt.Tooltip('Popular_Repository', title='Repository'),
            alt.Tooltip('Stars:Q', format=',d'),
            alt.Tooltip('Description', title='Description')
        ]
    ).properties(
        title='Top Repositories by Stars',
        width=600,
        height=400
    ) + alt.Chart(filtered_df).mark_rule().encode(
        y=alt.Y('Popular_Repository:N', sort='-x'),
        x=alt.X('Stars:Q'),
        color=alt.Color('Popular_Repository:N', legend=None)
    )

    with tab2:
        st.markdown("### 📈 Visual Analysis")
        
        # Stars vs Forks Distribution as Pie Chart
        st.markdown("#### 🔄 Stars vs Forks Distribution")
        
        # Calculate total stars and forks
        total_stars = filtered_df['Stars'].sum()
        total_forks = filtered_df['Forks'].sum()
        total_metrics = total_stars + total_forks
        
        # Create data for pie chart
        metrics_data = pd.DataFrame([
            {'Metric': 'Stars', 'Value': total_stars, 'Percentage': (total_stars/total_metrics)*100},
            {'Metric': 'Forks', 'Value': total_forks, 'Percentage': (total_forks/total_metrics)*100}
        ])
        
        # Create pie chart
        pie_chart = alt.Chart(metrics_data).mark_arc(innerRadius=50).encode(
            theta=alt.Theta(field='Value', type='quantitative'),
            color=alt.Color('Metric:N', scale=alt.Scale(domain=['Stars', 'Forks'],
                                                      range=['#1f77b4', '#2ca02c'])),
            tooltip=[
                alt.Tooltip('Metric:N', title='Metric'),
                alt.Tooltip('Value:Q', title='Count', format=','),
                alt.Tooltip('Percentage:Q', title='Percentage', format='.1f')
            ]
        ).properties(
            width=400,
            height=400,
            title={
                "text": "Distribution of Stars vs Forks",
                "fontSize": 16,
                "anchor": "middle"
            }
        )
        
        st.altair_chart(pie_chart, use_container_width=True)

        # Top Repositories Chart
        st.markdown("#### 🏆 Top Repositories")
        st.altair_chart(lollipop_chart, use_container_width=True)

    with tab3:
        st.markdown("### 📑 Data Explorer")
        
        # Repository Analysis
        st.markdown("#### � Repository Analysis")
        word_freq = analyze_descriptions(filtered_df)
        
        col1, col2 = st.columns([2, 1])
        with col1:
            # Common keywords bar chart
            keyword_chart = alt.Chart(pd.DataFrame({
                'word': word_freq.index,
                'frequency': word_freq.values
            })).mark_bar().encode(
                x='frequency:Q',
                y=alt.Y('word:N', sort='-x'),
                color=alt.value('#1f77b4'),
                tooltip=['word', 'frequency']
            ).properties(
                title='Common Keywords in Descriptions',
                width=400,
                height=200
            )
            st.altair_chart(keyword_chart)
        
        with col2:
            # Popularity Score
            st.markdown("#### 🌟 Popularity Scores")
            for _, repo in filtered_df.iterrows():
                score = calculate_popularity_score(repo['Stars'], repo['Forks'])
                st.metric(
                    label=repo['Popular_Repository'],
                    value=f"{score:.1f}%",
                    help="Score based on stars and forks relative to all repositories"
                )
        
        # Correlation Matrix
        st.markdown("#### 📊 Metric Correlations")
        corr_matrix = generate_correlation_matrix(filtered_df)
        corr_chart = alt.Chart(corr_matrix.reset_index().melt('index')).mark_rect().encode(
            x='index:O',
            y='variable:O',
            color='value:Q',
            tooltip=['index', 'variable', alt.Tooltip('value:Q', format='.2f')]
        ).properties(
            width=300,
            height=200
        )
        st.altair_chart(corr_chart)
        
        # Data Table
        st.markdown("#### �📋 All Repositories")
        st.dataframe(filtered_df[['Popular_Repository', 'PR_Username', 'Stars', 'Forks', 'PR_URL']])

        # Export Options
        st.markdown("#### 📥 Export Options")
        col1, col2, col3 = st.columns([1,1,2])
        with col1:
            st.download_button(
                "📊 Download Data",
                filtered_df.to_csv(index=False),
                file_name=f"{selected_topic}_data.csv",
                help="Download the current view as a CSV file"
            )
        with col2:
            st.download_button(
                "📈 Download Charts",
                get_chart_image(keyword_chart),
                file_name=f"{selected_topic}_charts.json",
                help="Download chart configurations as JSON"
            )

elif view_mode == "Compare Topics":
    # Comparison view adjustments
    num_topics = st.sidebar.slider("Number of Topics to Compare", min_value=2, max_value=5, value=2)
    
    # Topic selection with color coding
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']  # Color scheme for topics
    selected_topics = []
    topic_dfs = []
    
    for i in range(num_topics):
        topic = st.sidebar.selectbox(
            f'Select Topic {chr(65+i)}',  # Using A, B, C, D, E
            [t for t in df['Topics'].unique() if t not in selected_topics],
            key=f'topic_{i}'
        )
        selected_topics.append(topic)
        topic_df = df[df['Topics'] == topic].copy()
        topic_df['Topic'] = topic  # Add topic name for easier grouping
        topic_df['Color'] = colors[i]  # Assign color
        topic_dfs.append(topic_df)
    
    # Combine all selected topics' data
    combined_df = pd.concat(topic_dfs, ignore_index=True)
    
    # Display header with comparison title
    st.markdown(f"""
        <h1 style='text-align: center; color: #0066cc; margin-bottom: 2rem;'>
            🔍 Comparing Topics: {' vs '.join(selected_topics)}
        </h1>
    """, unsafe_allow_html=True)
    
    # Quick stats comparison
    st.markdown("### 📊 Quick Statistics")
    
    # Create metric columns dynamically based on number of topics
    metric_cols = st.columns(num_topics)
    
    # Display stats for each topic
    for i, (topic_df, col) in enumerate(zip(topic_dfs, metric_cols)):
        total_stars = topic_df['Stars'].sum()
        total_forks = topic_df['Forks'].sum()
        
        col.metric(
            f"⭐ {selected_topics[i]}",
            f"{total_stars:,} stars",
            f"{total_forks:,} forks"
        )

    # Quick stats comparison
    st.markdown("### 📊 Quick Statistics")
    
    # Create metric columns dynamically based on number of topics
    metric_cols = st.columns(num_topics)
    
    # Display stats for each topic
    for i, (topic_df, col) in enumerate(zip(topic_dfs, metric_cols)):
        total_stars = topic_df['Stars'].sum()
        total_forks = topic_df['Forks'].sum()
        avg_stars = int(total_stars / len(topic_df)) if len(topic_df) > 0 else 0
        avg_forks = int(total_forks / len(topic_df)) if len(topic_df) > 0 else 0
        
        col.metric(
            f"⭐ {selected_topics[i]}",
            f"{total_stars:,} stars",
            f"{total_forks:,} forks"
        )

    # Create tabs for organization
    tab1, tab2, tab3 = st.tabs(["📊 Overview", "📈 Visualizations", "📑 Analysis"])

    with tab1:
        # Repository comparison using cards
        st.markdown("### 🏆 Top Repositories by Topic")
        
        # Create columns dynamically based on number of topics
        topic_cols = st.columns(num_topics)
        
        for i, (topic_df, col) in enumerate(zip(topic_dfs, topic_cols)):
            with col:
                st.subheader(f'{selected_topics[i]}')
                if not topic_df.empty:
                    for _, row in topic_df.iterrows():
                        with st.container():
                            st.markdown(f"""
                                <div style='padding: 10px; border-radius: 5px; background-color: {colors[i]}15;'>
                                    <h4>{row['Popular_Repository']}</h4>
                                    <p>{row['Description']}</p>
                                    <p><b>Owner:</b> {row['PR_Username']}</p>
                                    <p>⭐ {row['Stars']:,} stars | 🍴 {row['Forks']:,} forks</p>
                                </div>
                            """, unsafe_allow_html=True)
                            st.markdown("---")

    with tab2:
        st.markdown("### 📊 Visual Comparisons")

        # Distribution charts for stars and forks
        st.subheader("Repository Distribution by Stars and Forks")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Calculate total stars for each topic
            stars_dist = []
            total_stars = combined_df['Stars'].sum()
            
            for topic in selected_topics:
                topic_stars = combined_df[combined_df['Topic'] == topic]['Stars'].sum()
                if topic_stars > 0:
                    stars_dist.append({
                        'Topic': topic,
                        'Value': topic_stars,
                        'Percentage': (topic_stars / total_stars) * 100,
                        'Type': 'Stars'
                    })
            
            stars_df = pd.DataFrame(stars_dist)
            
            # Create donut chart for stars distribution
            stars_chart = alt.Chart(stars_df).mark_arc(innerRadius=50).encode(
                theta=alt.Theta(field='Value', type='quantitative'),
                color=alt.Color(
                    'Topic:N',
                    scale=alt.Scale(range=colors[:num_topics])
                ),
                tooltip=[
                    alt.Tooltip('Topic:N', title='Topic'),
                    alt.Tooltip('Value:Q', title='Total Stars', format=','),
                    alt.Tooltip('Percentage:Q', title='Percentage', format='.1f')
                ]
            ).properties(
                width=300,
                height=300,
                title={
                    "text": "Stars Distribution",
                    "fontSize": 16,
                    "anchor": "middle"
                }
            )
            st.altair_chart(stars_chart)
            
        with col2:
            # Calculate total forks for each topic
            forks_dist = []
            total_forks = combined_df['Forks'].sum()
            
            for topic in selected_topics:
                topic_forks = combined_df[combined_df['Topic'] == topic]['Forks'].sum()
                if topic_forks > 0:
                    forks_dist.append({
                        'Topic': topic,
                        'Value': topic_forks,
                        'Percentage': (topic_forks / total_forks) * 100,
                        'Type': 'Forks'
                    })
            
            forks_df = pd.DataFrame(forks_dist)
            
            # Create donut chart for forks distribution
            forks_chart = alt.Chart(forks_df).mark_arc(innerRadius=50).encode(
                theta=alt.Theta(field='Value', type='quantitative'),
                color=alt.Color(
                    'Topic:N',
                    scale=alt.Scale(range=colors[:num_topics])
                ),
                tooltip=[
                    alt.Tooltip('Topic:N', title='Topic'),
                    alt.Tooltip('Value:Q', title='Total Forks', format=','),
                    alt.Tooltip('Percentage:Q', title='Percentage', format='.1f')
                ]
            ).properties(
                width=300,
                height=300,
                title={
                    "text": "Forks Distribution",
                    "fontSize": 16,
                    "anchor": "middle"
                }
            )
            st.altair_chart(forks_chart)
        
        # Bar chart for total metrics comparison
        st.subheader("Topic Comparison")

        # Calculate total metrics (Stars + Forks) for each topic
        topic_metrics = []
        for topic in selected_topics:
            topic_data = combined_df[combined_df['Topic'] == topic]
            stars = topic_data['Stars'].sum()
            forks = topic_data['Forks'].sum()
            topic_metrics.append({
                'Topic': topic,
                'Stars': stars,
                'Forks': forks,
                'Total': stars + forks
            })
        
        metrics_df = pd.DataFrame(topic_metrics)
        
        # Create the bar chart
        bar_chart = alt.Chart(metrics_df).transform_fold(
            ['Stars', 'Forks'],
            as_=['Metric', 'Value']
        ).mark_bar().encode(
            x=alt.X('Topic:N', title='Topics'),
            y=alt.Y('Value:Q', 
                   title='Count',
                   stack=True),
            color=alt.Color('Metric:N',
                          scale=alt.Scale(domain=['Stars', 'Forks'],
                                        range=['#1f77b4', '#2ca02c'])),
            tooltip=[
                alt.Tooltip('Topic:N', title='Topic'),
                alt.Tooltip('Stars:Q', title='Stars', format=','),
                alt.Tooltip('Forks:Q', title='Forks', format=','),
                alt.Tooltip('Total:Q', title='Total (Stars + Forks)', format=',')
            ]
        ).properties(
            width=700,
            height=400,
            title='Total Contributions by Topic (Stars + Forks)'
        )
        
        st.altair_chart(bar_chart, use_container_width=True)
        
        # Radar chart metrics
        st.subheader("Topic Metrics Comparison")
        metrics_df = pd.DataFrame([{
            'Topic': topic,
            'Stars': topic_df['Stars'].mean(),
            'Forks': topic_df['Forks'].mean(),
            'Popularity': topic_df.apply(lambda x: calculate_popularity_score(x['Stars'], x['Forks']), axis=1).mean()
        } for topic, topic_df in zip(selected_topics, topic_dfs)])
        
        # Normalize metrics for comparison
        for col in ['Stars', 'Forks', 'Popularity']:
            metrics_df[f'{col}_normalized'] = metrics_df[col] / metrics_df[col].max()
        
        # Create separate charts for each metric
        metric_charts = []
        for metric in ['Stars', 'Forks', 'Popularity']:
            chart = alt.Chart(metrics_df).mark_line(point=True).encode(
                x=alt.X('Topic:N', title=None),
                y=alt.Y(f'{metric}_normalized:Q', title=metric),
                color=alt.Color('Topic:N', scale=alt.Scale(range=colors[:num_topics])),
                tooltip=[
                    alt.Tooltip('Topic:N', title='Topic'),
                    alt.Tooltip(f'{metric}:Q', title=metric, format=',.0f')
                ]
            ).properties(
                width=200,
                height=200
            )
            metric_charts.append(chart)
        
        # Combine charts
        metrics_view = alt.hconcat(*metric_charts).properties(
            title='Metric Comparison Across Topics'
        )
        st.altair_chart(metrics_view, use_container_width=True)

        # Distribution comparison
        st.subheader("Metric Distributions")
        col1, col2 = st.columns(2)
        
        with col1:
            # Stars Distribution
            stars_hist = alt.Chart(combined_df).mark_bar(opacity=0.7).encode(
                x=alt.X('Stars:Q', bin=True, title='Stars Range'),
                y='count()',
                color='Topic:N',
                tooltip=['Topic:N', 'count()']
            ).properties(
                title='Stars Distribution',
                width=300,
                height=200
            )
            st.altair_chart(stars_hist)
        
        with col2:
            # Forks Distribution
            forks_hist = alt.Chart(combined_df).mark_bar(opacity=0.7).encode(
                x=alt.X('Forks:Q', bin=True, title='Forks Range'),
                y='count()',
                color='Topic:N',
                tooltip=['Topic:N', 'count()']
            ).properties(
                title='Forks Distribution',
                width=300,
                height=200
            )
            st.altair_chart(forks_hist)

        # Trend comparison
        st.subheader("Repository Growth Comparison")
        trend_chart = alt.Chart(combined_df).mark_line(point=True).encode(
            x=alt.X('Popular_Repository:N', title='Repositories'),
            y=alt.Y('Stars:Q', title='Stars'),
            color='Topic:N',
            tooltip=['Topic:N', 'Popular_Repository', alt.Tooltip('Stars:Q', format=',d')]
        ).properties(
            width=700,
            height=300,
            title='Star Count Trends'
        )
        st.altair_chart(trend_chart, use_container_width=True)

    with tab3:
        st.markdown("### 📑 Detailed Analysis")
        
        # Keyword analysis for all topics
        st.subheader("🔍 Common Keywords Analysis")
        
        # Create columns dynamically
        keyword_cols = st.columns(num_topics)
        
        for i, (topic_df, col) in enumerate(zip(topic_dfs, keyword_cols)):
            with col:
                word_freq = analyze_descriptions(topic_df)
                keyword_chart = alt.Chart(pd.DataFrame({
                    'word': word_freq.index,
                    'frequency': word_freq.values
                })).mark_bar().encode(
                    y=alt.Y('word:N', sort='-x', title=None),
                    x=alt.X('frequency:Q', title='Frequency'),
                    color=alt.value(colors[i]),
                    tooltip=['word', 'frequency']
                ).properties(
                    title=f'Keywords in {selected_topics[i]}',
                    width=200,
                    height=300
                )
                st.altair_chart(keyword_chart)
        
        # Detailed stats table
        st.subheader("📊 Comparative Statistics")
        stats_data = []
        for topic, topic_df in zip(selected_topics, topic_dfs):
            stats_data.append({
                'Topic': topic,
                'Total Repositories': len(topic_df),
                'Total Stars': topic_df['Stars'].sum(),
                'Average Stars': int(topic_df['Stars'].mean()),
                'Total Forks': topic_df['Forks'].sum(),
                'Average Forks': int(topic_df['Forks'].mean()),
                'Most Starred Repo': topic_df.loc[topic_df['Stars'].idxmax(), 'Popular_Repository'],
                'Most Forked Repo': topic_df.loc[topic_df['Forks'].idxmax(), 'Popular_Repository']
            })
        
        stats_df = pd.DataFrame(stats_data)
        st.dataframe(stats_df, use_container_width=True)
        
        # Export options
        st.markdown("### 📥 Export Options")
        col1, col2 = st.columns(2)
        
        with col1:
            st.download_button(
                "📊 Download Comparison Data",
                combined_df.to_csv(index=False),
                file_name=f"compare_{'_vs_'.join(selected_topics)}.csv",
                help="Download the comparison data as a CSV file"
            )
        
        with col2:
            charts_data = {
                'stars_distribution': stars_chart.to_dict(),
                'forks_distribution': forks_chart.to_dict(),
                'bar_chart': bar_chart.to_dict(),
                'metrics_view': metrics_view.to_dict()
            }
            st.download_button(
                "📈 Download Visualization Configs",
                str(charts_data),
                file_name=f"charts_{'_vs_'.join(selected_topics)}.json",
                help="Download chart configurations as JSON"
            )

elif view_mode == "All Rank":
    # All Rank view implementation with additional visualizations
    st.markdown("""
        <h1 style='text-align: center; color: #0066cc; margin-bottom: 2rem;'>
            🏆 GitHub Topic Rankings
        </h1>
    """, unsafe_allow_html=True)

    # Analysis Options in a clean container
    with st.container():
        st.markdown("### 📊 Analysis Options")
        col1, col2, col3 = st.columns([2,2,1])
        with col1:
            sort_by = st.selectbox("📋 Sort by", ['Stars', 'Forks'], index=0)
        with col2:
            sort_order = st.radio("📶 Sort Order", ['Descending', 'Ascending'], index=0, horizontal=True)
        with col3:
            st.markdown("")  # Spacer

    # Search bar for filtering topics

    search_term = st.text_input("Search Topics", "")

    # Apply all filters
    filtered_df = df[
        (df['Stars'] >= min_stars) & (df['Stars'] <= max_stars) &
        (df['Forks'] >= min_forks) & (df['Forks'] <= max_forks)
    ]

    # Apply sorting based on selection
    sorted_df = filtered_df.sort_values(by=sort_by, ascending=(sort_order == 'Ascending')).reset_index(drop=True)

    # Show Top N Topics by Stars/Forks
    st.subheader(f"Top {top_n} Topics by {sort_by}")
    top_n_df = get_top_n(sorted_df, sort_by, n=top_n)
    st.dataframe(top_n_df[['Topics', 'Popular_Repository', 'PR_Username', 'Stars', 'Forks']])

    # Show Most Forked Repository
    st.subheader("Most Forked Repository (All Topics)")
    most_forked = get_most_forked(sorted_df) if not sorted_df.empty else None
    if most_forked is not None:
        st.markdown(f"[{most_forked['Popular_Repository']}]({most_forked['PR_URL']}) by [{most_forked['PR_Username']}](https://github.com/{most_forked['PR_Username']}) - {most_forked['Forks']:,} Forks")

    # Overview scatter plot
    st.subheader("Overview of Topics by Stars and Forks")
    overview_scatter = alt.Chart(sorted_df).mark_circle(size=60).encode(
        x=alt.X('Stars:Q', title='Stars', scale=alt.Scale(type='log')),
        y=alt.Y('Forks:Q', title='Forks', scale=alt.Scale(type='log')),
        color=alt.Color('Topics:N', legend=None),
        tooltip=[
            alt.Tooltip('Topics', title='Topic'),
            alt.Tooltip('Popular_Repository', title='Repository'),
            alt.Tooltip('Stars:Q', format=',d'),
            alt.Tooltip('Forks:Q', format=',d'),
            alt.Tooltip('Description', title='Description')
        ]
    ).properties(width=700, height=400).interactive()
    st.altair_chart(overview_scatter)

    # Extra Visualization 1: Bar chart of stars and forks
    st.subheader("Stars and Forks by Topic")
    bar_chart = alt.Chart(sorted_df).mark_bar().encode(
        x=alt.X('Topics:N', title='Topics'),
        y=alt.Y('Stars:Q', title='Stars'),
        color=alt.Color('Topics:N', legend=None),
        tooltip=[
            alt.Tooltip('Topics', title='Topic'),
            alt.Tooltip('Stars:Q', format=',d'),
            alt.Tooltip('Forks:Q', format=',d')
        ]
    ).properties(width=700, height=400)
    st.altair_chart(bar_chart)

    # Extra Visualization 2: Line chart to show Stars trend
    st.subheader("Trend of Stars by Topic")
    line_chart = alt.Chart(sorted_df).mark_line(point=True).encode(
        x=alt.X('Topics:N', title='Topics'),
        y=alt.Y('Stars:Q', title='Stars'),
        color=alt.Color('Topics:N', legend=None),
        tooltip=[
            alt.Tooltip('Topics', title='Topic'),
            alt.Tooltip('Stars:Q', format=',d')
        ]
    ).properties(width=700, height=400)
    st.altair_chart(line_chart)

    # Display each topic in an expander with rank
    # Create tabs for better organization
    tab1, tab2 = st.tabs(["📊 Rankings", "📈 Visualizations"])
    
    with tab1:
        for i in range(len(sorted_df)):
            topic = sorted_df.iloc[i]
            with st.expander(f"🏅 Rank {i+1}: {topic['Topics']} ({topic['Stars']:,} ⭐)", expanded=i<3):
                col1, col2 = st.columns([3,1])
                with col1:
                    st.markdown(f"""
                        #### 📝 Description
                        {topic['Description']}
                        
                        #### 📦 Popular Repository
                        [{topic['Popular_Repository']}]({topic['PR_URL']})
                        
                        👤 **Owner:** [{topic['PR_Username']}](https://github.com/{topic['PR_Username']})
                    """)
                with col2:
                    st.metric("⭐ Stars", f"{topic['Stars']:,}")
                    st.metric("🍴 Forks", f"{topic['Forks']:,}")
                    
                    # Mini Chart
                    mini_chart = alt.Chart(pd.DataFrame([topic])).mark_bar().encode(
                        x=alt.X('Stars:Q', title='Stars'),
                        y=alt.Y('Forks:Q', title='Forks'),
                        color=alt.value('#0066cc')
                    ).properties(width=200, height=100)
                    st.altair_chart(mini_chart)
    
    with tab2:
        st.markdown("### 📊 Visualization Dashboard")
        
    # Download all filtered data
    st.download_button(
        "⬇️ Download Complete Dataset",
        sorted_df.to_csv(index=False),
        file_name="github_topics_ranking.csv",
        help="Download the complete dataset as a CSV file"
    )
