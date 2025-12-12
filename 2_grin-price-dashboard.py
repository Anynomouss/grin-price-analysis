
"""
Author: Anynomous
Grin Price analyzer Part 2 Interactive Grin Price Dashboard in browser

INSTALL DEPENDENCIES:
    Windows: pip install pandas plotly dash dash-bootstrap-components
    Linux/Mac: pip3 install pandas plotly dash dash-bootstrap-components
RUN SCRIPT:
    Windows: python 2_grin-price-dashboard.py
    Linux/Mac: python3 2_grin-price-dashboard.py

To open the interactive dashboard follow the instructions printed in the command line,
open http://127.0.0.1:8050 in your browser
"""

import os
import threading
import pandas as pd
import plotly.graph_objs as go
from dash import Dash, dcc, html, dependencies
import dash_bootstrap_components as dbc

## Load historic price data from CSV file
csv_file = "grin_price_data.csv"
df = pd.read_csv(csv_file)

## Convert timestamp from milliseconds to datetime format
df['timestamp_ms'] = pd.to_datetime(df['timestamp_ms'], unit='ms')

## Rename price column for clarity
df.rename(columns={'price_usd': 'Price'}, inplace=True)

## Compute moving averages for different time windows
df['MA_50'] = df['Price'].rolling(window=50).mean()
df['MA_100'] = df['Price'].rolling(window=100).mean()
df['MA_200'] = df['Price'].rolling(window=200).mean()
df['MA_350'] = df['Price'].rolling(window=350).mean()  # ~50 weeks

## Define colours for moving average lines
ma_colors = {
    "MA_50": "orange",
    "MA_100": "purple",
    "MA_200": "green",
    "MA_350": "red"
}

## Create Dash app with Bootstrap styling
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Grin Price Dashboard"

## Apply global font style (Consolas) using inline CSS
app.layout = dbc.Container([
    html.H1("Grin Price Dashboard", className="text-center my-3", style={"font-family": "Consolas"}),

    ## Tabs for switching between Line Chart and Candlestick Chart
    dcc.Tabs(id="tabs", value="line", children=[
        dcc.Tab(label="Price Line Chart", value="line", style={"font-family": "Consolas"}),
        dcc.Tab(label="Candlestick Chart", value="candlestick", style={"font-family": "Consolas"})
    ]),

    ## Checklist for toggling moving averages
    html.Div([
        dcc.Checklist(
            id="ma-options",
            options=[
                {"label": "50-day", "value": "MA_50"},
                {"label": "100-day", "value": "MA_100"},
                {"label": "200-day", "value": "MA_200"},
                {"label": "50 weeks", "value": "MA_350"}
            ],
            value=[],  ## Default: none selected
            inline=True,
            style={"font-family": "Consolas"}
        )
    ], className="my-2"),

    ## Graph container for price chart
    dcc.Graph(id="price-graph", style={"height": "80vh", "font-family": "Consolas"}),

    ## Footer with CoinGecko attribution aligned to the right
    html.Div(
        html.A([
            html.Span("Powered by CoinGecko", style={"font-size": "16px", "vertical-align": "middle", "font-family": "Consolas"})
        ], href="https://www.coingecko.com", target="_blank", style={"text-decoration": "none", "color": "inherit"}),
        style={"text-align": "right", "margin-top": "20px", "margin-right": "10px"}
    )
], style={"font-family": "Consolas"})  ## Apply Consolas globally to container


## Callback to update chart and preserve zoom state
@app.callback(
    dependencies.Output("price-graph", "figure"),
    [dependencies.Input("tabs", "value"),
     dependencies.Input("ma-options", "value"),
     dependencies.Input("price-graph", "relayoutData")]
)
def render_content(tab, selected_mas, relayoutData):
    ## Preserve zoom ranges if available
    x_range = None
    y_range = None
    if relayoutData:
        if "xaxis.range[0]" in relayoutData and "xaxis.range[1]" in relayoutData:
            x_range = [relayoutData["xaxis.range[0]"], relayoutData["xaxis.range[1]"]]
        if "yaxis.range[0]" in relayoutData and "yaxis.range[1]" in relayoutData:
            y_range = [relayoutData["yaxis.range[0]"], relayoutData["yaxis.range[1]"]]

    ## Create empty figure
    fig = go.Figure()

    ## Render Line Chart tab
    if tab == "line":
        ## Add base price line
        fig.add_trace(go.Scatter(
            x=df['timestamp_ms'],
            y=df['Price'],
            mode='lines',
            name='Grin Price (USD)',
            line=dict(color='blue')
        ))

        ## Add selected moving averages
        for ma in selected_mas:
            fig.add_trace(go.Scatter(
                x=df['timestamp_ms'],
                y=df[ma],
                mode='lines',
                name=ma.replace("_", " ").replace("MA", "").strip() + " MA",
                line=dict(color=ma_colors[ma])
            ))

        ## Configure layout for line chart
        fig.update_layout(
            title="Grin Price Line Chart",
            xaxis_title="Date",
            yaxis_title="Price (USD)",
            xaxis=dict(rangeslider=dict(visible=True), type="date"),
            yaxis=dict(fixedrange=False),
            font=dict(family="Consolas")  ## Apply Consolas to chart text
        )

    ## Render Candlestick tab

    elif tab == "candlestick":
        ## Resample data to weekly frequency and compute OHLC values
        weekly_df = df.resample('W', on='timestamp_ms').agg({
            'Price': ['first', 'max', 'min', 'last']
        }).reset_index()
    
        ## Rename columns for clarity
        weekly_df.columns = ['Week', 'Open', 'High', 'Low', 'Close']
    
        ## Create candlestick-like boxplots for each week
        for i in range(len(weekly_df)):
            color = 'green' if i > 0 and weekly_df['Close'].iloc[i] >= weekly_df['Open'].iloc[i-1] else 'red'
            fig.add_trace(go.Box(
                y=[weekly_df['Low'].iloc[i], weekly_df['Open'].iloc[i], weekly_df['Close'].iloc[i], weekly_df['High'].iloc[i]],
                x=[weekly_df['Week'].iloc[i]] * 4,
                name=str(weekly_df['Week'].iloc[i].date()),
                marker_color=color,
                boxpoints=False,
                line=dict(color=color),
                hovertext=f"Open: {weekly_df['Open'].iloc[i]:.4f}<br>Close: {weekly_df['Close'].iloc[i]:.4f}<br>High: {weekly_df['High'].iloc[i]:.4f}<br>Low: {weekly_df['Low'].iloc[i]:.4f}"
            ))
    
        ## Add selected moving averages (still daily)
        for ma in selected_mas:
            fig.add_trace(go.Scatter(
                x=df['timestamp_ms'],
                y=df[ma],
                mode='lines',
                name=ma.replace("_", " ").replace("MA", "").strip() + " MA",
                line=dict(color=ma_colors[ma])
            ))
    
        ## Configure layout for candlestick chart
        fig.update_layout(
            title="Grin Price Weekly Candlestick Chart",
            xaxis_title="Week",
            yaxis_title="Price (USD)",
            showlegend=False,
            xaxis=dict(rangeslider=dict(visible=True), type="date"),
            yaxis=dict(fixedrange=False),
            font=dict(family="Consolas")
        )


    ## Apply preserved zoom ranges if available
    if x_range:
        fig.update_xaxes(range=x_range)
    if y_range:
        fig.update_yaxes(range=y_range)

    return fig

## Function to run Dash server
def run_dash():
    app.run(debug=False)

## Main entry point
if __name__ == "__main__":
    ## Start Dash in a separate thread
    dash_thread = threading.Thread(target=run_dash)
    dash_thread.daemon = True
    dash_thread.start()

    print("Dashboard running at http://127.0.0.1:8050")
    print("Type 'q' and press Enter to quit, or press CTRL+C to quit the server.")

    ## Interactive quit loop
    while True:
        user_input = input()
        if user_input.strip().lower() == 'q':
            print("Stopping server...")
            os._exit(0)  ## Force exit
