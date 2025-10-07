# GitHub Topics Explorer

This is a Streamlit application that visualizes GitHub topics data, allowing users to explore and compare different GitHub topics based on repository statistics.

## Features

- Single Topic View: Detailed analysis of individual topics
- Compare Topics: Compare up to 5 different topics
- All Rank View: Overall ranking and comparison of all topics
- Interactive visualizations with Altair
- Metric correlations and common keywords analysis
- Repository distribution analysis

## Installation

1. Clone this repository:
```bash
git clone https://github.com/JamesVSeVERYBODY2/github_topic_scraping.git
cd github_topic_scraping
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the Streamlit app:
```bash
streamlit run streamlit_app.py
```

## Data Source

The application uses data from GitHub Topics, stored in `GitHub_topics_detailed.csv`.

## Visualizations

- Repository distribution by stars range
- Topic comparison bar charts
- Metric correlations heatmap
- Common keywords analysis
- Stars and forks trends

## Usage

1. Select a view mode (Single Topic, Compare Topics, or All Rank)
2. Use the sidebar filters to customize your analysis
3. Interact with the visualizations to explore the data
4. Export data and charts as needed

## License

MIT License
