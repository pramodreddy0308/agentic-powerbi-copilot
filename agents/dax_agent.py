class DAXAgent:

    def generate(self, semantic_model):

        return {
            "measures": [
                {
                    "measure_name": "Total Sales",
                    "dax_expression": "SUM(MainTable[Sales])",
                    "description": "Test Measure"
                }
            ]
        }