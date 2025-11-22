import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import itertools

class Visualizer:
    @staticmethod
    def _map_genotype_to_phenotype(genotype, traits):
        """Helper to map a combined genotype string (e.g., 'BbHh') to its combined phenotype string (e.g., 'Brown / Hairy')."""
        phenotype_parts = []
        current_index = 0
        
        for trait in traits:
            # Each trait code part is 2 characters long
            genotype_part = genotype[current_index : current_index + 2]
            current_index += 2

            # Determine Appearance: Strong appearance if it contains the strong version
            pheno = trait.rec_pheno
            if trait.dominant in genotype_part:
                pheno = trait.dom_pheno
            
            phenotype_parts.append(pheno)
            
        return " / ".join(phenotype_parts)

    @staticmethod
    def plot_punnett_heatmap(gametes1, gametes2, punnett_grid, traits):
        """Plots the Punnett square as an interactive Plotly heatmap, colored by phenotype."""
        
        data = np.array(punnett_grid)
        rows, cols = data.shape
        
        # 1. Map every genotype in the grid to its phenotype
        phenotype_grid = np.empty(data.shape, dtype=object)
        for i in range(rows):
            for j in range(cols):
                phenotype_grid[i, j] = Visualizer._map_genotype_to_phenotype(data[i, j], traits)
        
        # 2. Get unique phenotypes and assign them a numerical index (for coloring)
        all_phenotypes = phenotype_grid.flatten()
        unique_phenotypes = sorted(list(set(all_phenotypes)))
        
        # Map phenotype string to a numerical color index
        phenotype_to_index = {pheno: i for i, pheno in enumerate(unique_phenotypes)}
        
        # 3. Create the numerical color data (z-values) for the heatmap
        color_data = np.empty(data.shape)
        hover_text = []
        
        for i in range(rows):
            row_text = []
            for j in range(cols):
                phenotype = phenotype_grid[i, j]
                genotype = data[i, j]
                
                # Set the color index
                color_data[i, j] = phenotype_to_index[phenotype]
                
                # Interactive tooltip text
                row_text.append(f"**Appearance:** {phenotype}<br>Trait Code: {genotype}")
            hover_text.append(row_text)

        # Use a qualitative color scale for distinct phenotypes
        # Plotly's 'Pastel' or 'D3' are good for this purpose
        num_colors = len(unique_phenotypes)
        
        # Create Plotly Heatmap
        fig = go.Figure(data=go.Heatmap(
            z=color_data,
            x=gametes1,
            y=gametes2,
            text=data, # Genotype displayed as cell text
            hovertext=hover_text, # Phenotype/Genotype in hover
            hoverinfo='text',
            colorscale=px.colors.qualitative.Plotly[:num_colors], # Use distinct colors
            zmin=0,
            zmax=num_colors - 1,
            colorbar=dict(
                tickvals=list(phenotype_to_index.values()),
                ticktext=list(phenotype_to_index.keys()),
                len=0.5,
                title='Appearance'
            )
        ))
        
        # Update layout for better display
        fig.update_layout(
            title='Offspring Trait Codes (Gene Combinations) Heatmap',
            xaxis_title="Father's Half-Codes (Gametes)",
            yaxis_title="Mother's Half-Codes (Gametes)",
            xaxis={'side': 'top'},
            width=800,
            height=800
        )

        st.plotly_chart(fig, use_container_width=True)

    @staticmethod
    def plot_phenotype_bar_chart(phenotype_probs):
        """Plots the phenotype probabilities as a 2D horizontal bar chart."""
        
        phenotypes = list(phenotype_probs.keys())
        probabilities = list(phenotype_probs.values())
        
        # Create a horizontal bar chart
        df = pd.DataFrame({'Appearance Combination': phenotypes, 'Chance (%)': probabilities})
        
        # Map probabilities to a distinct color scale
        fig = px.bar(
            df, 
            y='Appearance Combination', 
            x='Chance (%)', 
            orientation='h',
            title='Offspring Appearance Chances',
            color='Chance (%)', # Color by probability value
            color_continuous_scale=px.colors.sequential.Greens
        )

        # Update layout for clarity
        fig.update_layout(
            yaxis_title=None, # Clearer for horizontal
            xaxis_title="Chance (% - 100% Total)",
            xaxis_range=[0, 100],
            height=400 + 30 * len(phenotypes) # Dynamic height based on number of bars
        )

        st.plotly_chart(fig, use_container_width=True)