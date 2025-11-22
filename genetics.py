import itertools
import collections

class Trait:
    """Represents a single trait with Strong/Weak gene versions and their resulting appearances."""
    def __init__(self, name, dominant_allele, recessive_allele, dominant_phenotype, recessive_phenotype):
        self.name = name
        self.dominant = dominant_allele
        self.recessive = recessive_allele
        # *** These two attributes are essential for the heatmap coloring ***
        self.dom_pheno = dominant_phenotype
        self.rec_pheno = recessive_phenotype

    def __str__(self):
        return f"Trait: {self.name} ({self.dominant}/{self.recessive})"


class Parent:
    """Represents a parent carrying multiple pairs of trait codes."""
    def __init__(self, name, genotypes):
        # Genotypes is a list of strings, e.g., ['Bb', 'Hh', 'Ss']
        self.name = name
        self.genotypes = genotypes
        self.full_genotype = "".join(genotypes) # The full trait code
        self.validate_genotype()

    def validate_genotype(self):
        for g in self.genotypes:
            if len(g) != 2:
                raise ValueError(f"Invalid trait code '{g}'. Each trait must have 2 gene versions.")
        
    def get_gametes(self):
        """Generates all possible offspring half-codes (gametes) based on independent sorting."""
        # Split each genotype (e.g., 'Bb') into its individual alleles (['B', 'b'])
        alleles_per_trait = [[allele for allele in g] for g in self.genotypes]
        
        # Use itertools.product to find all combinations (e.g., B & H, B & h, b & H, b & h)
        gamete_combinations = list(itertools.product(*alleles_per_trait))
        
        # Join the alleles in each combination to form gametes (e.g., 'BH', 'Bh')
        gametes = ["".join(g) for g in gamete_combinations]
        
        # The set handles duplicates (e.g., if a parent is BBHh, BH and BH are both possible)
        return sorted(list(set(gametes)))

class OffspringSimulator:
    def __init__(self, parent1, parent2, traits):
        self.parent1 = parent1
        self.parent2 = parent2
        self.traits = traits # List of Trait objects

    def generate_punnett_square(self):
        """Generates the gametes and the Punnett square grid of all resulting offspring genotypes."""
        gametes1 = self.parent1.get_gametes()
        gametes2 = self.parent2.get_gametes()
        
        punnett_grid = []
        offspring_list = []
        
        # Iterate through all combinations of gametes
        for g2 in gametes2: # Mother (rows)
            row = []
            for g1 in gametes1: # Father (columns)
                # Combine two half-codes to form the full trait code
                combined_genotype = self._combine_gametes(g1, g2)
                row.append(combined_genotype)
                offspring_list.append(combined_genotype)
            punnett_grid.append(row)
            
        return gametes1, gametes2, punnett_grid, offspring_list

    def _combine_gametes(self, gamete1, gamete2):
        """Combines two half-codes (gametes) into a single, sorted full trait code (genotype)."""
        combined_alleles = []
        
        # Iterate through traits, combining the corresponding alleles from each gamete
        for i in range(len(self.traits)):
            allele1 = gamete1[i]
            allele2 = gamete2[i]
            
            # Sort the two alleles (e.g., bB -> Bb)
            combined_alleles.append("".join(sorted([allele1, allele2])))
            
        return "".join(combined_alleles)

    def calculate_phenotype_probabilities(self, offspring_list):
        """Calculates the frequency and chance of each resulting appearance."""
        counts = collections.Counter(offspring_list)
        total = len(offspring_list)
        phenotype_counts = collections.defaultdict(int)
        
        # Map trait codes to appearances
        for genotype, count in counts.items():
            phenotype_parts = []
            current_index = 0
            
            for trait in self.traits:
                # Each trait code part is 2 characters long
                genotype_part = genotype[current_index : current_index + 2]
                current_index += 2

                # Determine Appearance: Strong appearance if it contains the strong version
                pheno = trait.rec_pheno
                if trait.dominant in genotype_part:
                    pheno = trait.dom_pheno
                
                phenotype_parts.append(pheno)
                
            full_phenotype = " / ".join(phenotype_parts)
            phenotype_counts[full_phenotype] += count

        # Calculate Appearance Chances
        phenotype_probabilities = {
            pheno: round((count / total) * 100, 2)
            for pheno, count in phenotype_counts.items()
        }
        
        # Calculate Trait Code Chances
        genotype_probabilities = {
             g: round((c / total) * 100, 2) for g, c in counts.items()
        }
        
        return genotype_probabilities, phenotype_probabilities