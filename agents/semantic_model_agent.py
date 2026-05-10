class SemanticModelAgent:

    def generate(self, profile):

        semantic_model = {
            "fact_tables": [],
            "dimension_tables": [],
            "relationships": [],
            "hierarchies": []
        }

        tables = profile["tables"]

        for table_name, table_data in tables.items():

            fact_table = {
                "table_name": table_name,
                "measures": [],
                "dimensions": [],
                "dates": [],
                "identifiers": []
            }

            columns = table_data["columns"]

            for column in columns:

                column_name = column["column_name"]
                column_type = column["column_type"]

                # MEASURES
                if column_type == "measure":

                    fact_table["measures"].append(
                        column_name
                    )

                # DIMENSIONS
                elif column_type == "dimension":

                    fact_table["dimensions"].append(
                        column_name
                    )

                # DATES
                elif column_type == "date":

                    fact_table["dates"].append(
                        column_name
                    )

                # IDENTIFIERS
                elif column_type == "identifier":

                    fact_table["identifiers"].append(
                        column_name
                    )

            # ADD FACT TABLE
            semantic_model["fact_tables"].append(
                fact_table
            )

            # CREATE DIMENSION TABLES
            for dimension in fact_table["dimensions"]:

                dim_table_name = (
                    "Dim"
                    + dimension.replace(" ", "")
                )

                semantic_model[
                    "dimension_tables"
                ].append({

                    "table_name": dim_table_name,

                    "source_column": dimension,

                    "attributes": [
                        dimension
                    ]
                })

            # CREATE IDENTIFIER DIMENSIONS
            for identifier in fact_table["identifiers"]:

                dim_table_name = (
                    "Dim"
                    + identifier.replace(" ", "")
                )

                semantic_model[
                    "dimension_tables"
                ].append({

                    "table_name": dim_table_name,

                    "source_column": identifier,

                    "attributes": [
                        identifier
                    ]
                })

            # CREATE DATE DIMENSIONS
            for date_column in fact_table["dates"]:

                semantic_model[
                    "dimension_tables"
                ].append({

                    "table_name":
                        f"Dim{date_column.replace(' ', '')}",

                    "source_column": date_column,

                    "attributes": [
                        "Year",
                        "Quarter",
                        "Month",
                        "Week",
                        "Day"
                    ]
                })

            # CREATE RELATIONSHIPS
            for identifier in fact_table["identifiers"]:

                relationship = {

                    "from_table": table_name,

                    "from_column": identifier,

                    "to_table":
                        f"Dim{identifier.replace(' ', '')}",

                    "to_column": identifier,

                    "relationship_type":
                        "many-to-one"
                }

                semantic_model[
                    "relationships"
                ].append(relationship)

            # AUTO-GENERATE HIERARCHIES
            hierarchy_levels = []

            available_columns = [
                c["column_name"]
                for c in columns
            ]

            # GEOGRAPHY HIERARCHY
            geo_hierarchy = []

            for geo_col in [
                "Country",
                "Region",
                "State",
                "City"
            ]:

                if geo_col in available_columns:
                    geo_hierarchy.append(geo_col)

            if len(geo_hierarchy) >= 2:

                semantic_model[
                    "hierarchies"
                ].append({

                    "hierarchy_name":
                        "Geography",

                    "levels":
                        geo_hierarchy
                })

            # PRODUCT HIERARCHY
            product_hierarchy = []

            for prod_col in [
                "Category",
                "Sub-Category",
                "Product Name",
                "Product"
            ]:

                if prod_col in available_columns:
                    product_hierarchy.append(
                        prod_col
                    )

            if len(product_hierarchy) >= 2:

                semantic_model[
                    "hierarchies"
                ].append({

                    "hierarchy_name":
                        "Product",

                    "levels":
                        product_hierarchy
                })

            # DATE HIERARCHY
            for date_column in fact_table["dates"]:

                semantic_model[
                    "hierarchies"
                ].append({

                    "hierarchy_name":
                        f"{date_column} Hierarchy",

                    "levels": [
                        "Year",
                        "Quarter",
                        "Month",
                        "Day"
                    ]
                })

        return semantic_model
