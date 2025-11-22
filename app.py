# app.py (FINAL – polished UI + summary paragraph)
import streamlit as st
from genetics import Trait, Parent, OffspringSimulator
from visualizer import Visualizer
from file_manager import FileManager
import string
import re
import pandas as pd

# ---------- Page config ----------
st.set_page_config(
    page_title="Genetic Trait Simulator",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------- CSS (custom UI polish) ----------
st.markdown(
    """
    <style>
    .reportview-container {
        background: linear-gradient(180deg, #f7fbff 0%, #ffffff 100%);
    }
    .card {
        background: #ffffff;
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0 6px 18px rgba(18, 66, 125, 0.06);
        margin-bottom: 12px;
    }
    .muted { color:#60738b; font-size:13px; }
    .trait-card {
        border-left: 6px solid #1976d2;
        padding-left: 12px;
    }
    .section-title {
        font-weight:700;
        color:#073763;
        margin-bottom:6px;
    }
    .streamlit-expanderHeader {
        font-weight:700;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True
)

# ---------- Header ----------
st.markdown(
    "<div class='card'>"
    "<h2>🌱 Genetic Trait Simulator</h2>"
    "<div class='muted'>Select Parent Genotypes and get the Result Genotype</div>"
    "</div>",
    unsafe_allow_html=True
)

# ---------- Top controls ----------
colA, colB, colC = st.columns([1.4, 1.2, 1])
with colA:
    num_traits = st.selectbox("Number of Traits (N):", [1, 2, 3], index=2)
with colB:
    show_advanced = st.checkbox("Show Advanced / Debug Info")
with colC:
    minimal_mode = st.checkbox("Minimal Mode")

# ---------- Info block ----------
if not minimal_mode:
    with st.expander("🧬 Quick explanation"):
        st.write(
            "- Define up to 3 traits.\n"
            "- Select parent genotypes.\n"
            "- System simulates offspring outcomes.\n"
            "- View phenotype probabilities, genotype combinations, and heatmaps."
        )

# ---------- Data Structures ----------
all_traits = []
trait_inputs = []

# ---------- Helper functions ----------
def get_trait_options(dom, rec, dom_pheno, rec_pheno):
    possible = [dom+dom, dom+rec, rec+rec]
    labels = [
        f"Two Strong ({dom+dom}) — {dom_pheno}",
        f"Strong+Weak ({dom+rec}) — {dom_pheno}",
        f"Two Weak ({rec+rec}) — {rec_pheno}"
    ]
    return possible, labels

def is_valid_genotype(glist, traits):
    if len(glist) != len(traits):
        return False
    for g, t in zip(glist, traits):
        if len(g) != 2:
            return False
        if g[0] not in [t.dominant, t.recessive] or g[1] not in [t.dominant, t.recessive]:
            return False
    return True

# ---------- TRAIT DEFINITION (HIDDEN DROPDOWN) ----------
with st.expander("🧬 1. Define Traits (Click to expand)", expanded=False):

    st.markdown(
        "<div class='card'><div class='section-title'>Define Traits</div></div>",
        unsafe_allow_html=True
    )

    trait_cols = st.columns([1, 1, 1])

    for i in range(num_traits):
        col = trait_cols[i]
        with col:
            st.markdown("<div class='card trait-card'>", unsafe_allow_html=True)

            default_dom = ['B', 'H', 'S'][i]
            default_rec = default_dom.lower()
            default_name = ['Eye Color', 'Hair Color', 'Skin Color'][i]
            default_dom_pheno = ['Brown', 'Black', 'Dark'][i]
            default_rec_pheno = ['Blue', 'Blond', 'Light'][i]

            name = st.text_input(f"Trait {i+1} Name", default_name, key=f"name_{i}")

            st.write("**Strong (dominant)**")
            dom = st.text_input("Allele code", default_dom, max_chars=1, key=f"dom_{i}")
            domp = st.text_input("Appearance", default_dom_pheno, key=f"domp_{i}")

            st.write("**Weak (recessive)**")
            rec = st.text_input("Allele code ", default_rec, max_chars=1, key=f"rec_{i}")
            recp = st.text_input("Appearance ", default_rec_pheno, key=f"recp_{i}")

            try:
                trait = Trait(name, dom, rec, domp, recp)
                all_traits.append(trait)
                g, l = get_trait_options(dom, rec, domp, recp)
                trait_inputs.append({"name": name, "genotypes": g, "labels": l})
            except:
                st.warning("Complete all fields.")

            st.markdown("</div>", unsafe_allow_html=True)

# ---------- PARENT INPUT ----------
st.markdown(
    "<div class='card'><div class='section-title'>2. Select Parents’ Genotypes</div></div>",
    unsafe_allow_html=True
)

if len(all_traits) == num_traits:

    father_gen, mother_gen = [], []
    cF, cM = st.columns(2)

    with cF:
        st.markdown("<div class='card'><b>Father</b></div>", unsafe_allow_html=True)
        for i, block in enumerate(trait_inputs):
            sel = st.selectbox(f"Father — {block['name']}", block['labels'], index=1, key=f"F_{i}")
            m = re.search(r'\((.*?)\)', sel)
            father_gen.append(m.group(1))

    with cM:
        st.markdown("<div class='card'><b>Mother</b></div>", unsafe_allow_html=True)
        for i, block in enumerate(trait_inputs):
            sel = st.selectbox(f"Mother — {block['name']}", block['labels'], index=1, key=f"M_{i}")
            m = re.search(r'\((.*?)\)', sel)
            mother_gen.append(m.group(1))

    # ---------- Validate ----------
    if not is_valid_genotype(father_gen, all_traits):
        st.error("Father's genotypes invalid.")
    elif not is_valid_genotype(mother_gen, all_traits):
        st.error("Mother's genotypes invalid.")
    else:
        if st.button("Simulate Inheritance"):
            try:
                parent1 = Parent("Father", father_gen)
                parent2 = Parent("Mother", mother_gen)

                sim = OffspringSimulator(parent1, parent2, all_traits)
                gam1, gam2, grid, offspring = sim.generate_punnett_square()
                gen_probs, ph_probs = sim.calculate_phenotype_probabilities(offspring)

                # ---------- RESULTS ----------
                st.markdown(
                    "<div class='card'><div class='section-title'>3. Offspring Predictions</div></div>",
                    unsafe_allow_html=True
                )

                # BEST phenotype
                if ph_probs:
                    best = max(ph_probs, key=ph_probs.get)
                    st.success(
                        f"Most likely appearance: **{best}** ({ph_probs[best]}%)",
                        icon="🏆"
                    )

                # ---------- SUMMARY PARAGRAPH ----------
                st.markdown("<div class='card'><b>Summary (Paragraph Form)</b></div>", unsafe_allow_html=True)

                summary_text = (
                    f"Based on the parents' genetic combinations "
                    f"({parent1.full_genotype} × {parent2.full_genotype}), "
                    f"the most likely appearance for the offspring is **{best}**, "
                    f"with a probability of **{ph_probs[best]}%**. "
                )

                # Add other outcomes
                other = {k: v for k, v in ph_probs.items() if k != best}
                if other:
                    summary_text += "Other possible appearances include: "
                    summary_text += ", ".join(
                        [f"**{o}** ({p}%)" for o, p in sorted(other.items(), key=lambda x: -x[1])]
                    ) + "."
                else:
                    summary_text += "No other appearance combinations were predicted."

                st.write(summary_text)

                # ---------- PHENOTYPE TABLE + CHART ----------
                ph_df = pd.DataFrame(ph_probs.items(), columns=["Appearance", "Chance (%)"])
                c1, c2 = st.columns([1.1, 1])
                with c1:
                    st.markdown("<div class='card'><b>Appearance Chances</b></div>", unsafe_allow_html=True)
                    st.dataframe(ph_df.sort_values("Chance (%)", ascending=False), use_container_width=True)
                with c2:
                    st.markdown("<div class='card'><b>Chart</b></div>", unsafe_allow_html=True)
                    Visualizer.plot_phenotype_bar_chart(ph_probs)

                # ---------- GENOTYPES ----------
                with st.expander("View Genotype Probabilities"):
                    gdf = pd.DataFrame(gen_probs.items(), columns=["Genotype", "Chance (%)"])
                    st.dataframe(gdf.sort_values("Chance (%)", ascending=False), use_container_width=True)

                # ---------- HEATMAP ----------
                if num_traits in [2, 3]:
                    with st.expander("Punnett Square Heatmap"):
                        Visualizer.plot_punnett_heatmap(gam1, gam2, grid, all_traits)

                # ---------- ADVANCED MODE ----------
                if show_advanced:
                    with st.expander("Advanced Info"):
                        st.write("Father gametes:", parent1.get_gametes())
                        st.write("Mother gametes:", parent2.get_gametes())
                        st.write("Raw Father Genotype:", parent1.full_genotype)
                        st.write("Raw Mother Genotype:", parent2.full_genotype)

                # ---------- SAVE ----------
                save_obj = {
                    "num_traits": num_traits,
                    "traits": [t.name for t in all_traits],
                    "parent1_genotype": parent1.full_genotype,
                    "parent2_genotype": parent2.full_genotype,
                    "phenotype_results": ph_probs
                }
                FileManager.save_results(f"data/results_{num_traits}trait.json", save_obj)

            except Exception as e:
                st.error(f"Simulation error: {str(e)}")

# ---------- HISTORY ----------
if st.button("View Past Results"):
    try:
        data = FileManager.load_results(f"data/results_{num_traits}trait.json")
        if not data:
            st.info("No past results.")
        else:
            st.markdown("<div class='card'><b>Past Results</b></div>", unsafe_allow_html=True)
            for entry in data[-5:][::-1]:
                traits = ", ".join(entry["traits"])
                st.write(f"**Traits:** {traits} • **Parents:** {entry['parent1_genotype']} × {entry['parent2_genotype']}")
                ph = entry["phenotype_results"]
                dfh = pd.DataFrame(ph.items(), columns=["Appearance", "Chance (%)"])
                st.dataframe(dfh, use_container_width=True)
                st.markdown("---")
    except:
        st.error("Could not load past results.")
