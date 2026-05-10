from typing import Any, Dict


class ProfilingAgent:

    def profile(self, data_context: Dict[str, Any]):

        tables = {}

        for table_name, df in data_context.items():

            columns = []

            for col in df.columns:

                dtype = str(df[col].dtype)

                null_pct = round(
                    (df[col].isnull().sum() / len(df)) * 100,
                    2
                )

                cardinality = int(df[col].nunique())

                sample_values = (
                    df[col]
                    .dropna()
                    .astype(str)
                    .unique()[:5]
                    .tolist()
                )

                column_type = self.detect_column_type(
                    col,
                    dtype,
                    cardinality
                )

                columns.append({
                    "column_name": col,
                    "data_type": dtype,
                    "column_type": column_type,
                    "null_percentage": null_pct,
                    "cardinality": cardinality,
                    "sample_values": sample_values
                })

            tables[table_name] = {
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": columns,
                "likely_table_type":
                    self.detect_table_type(columns)
            }

        return {
            "tables": tables
        }

    def detect_column_type(
        self,
        column_name,
        dtype,
        cardinality
    ):

        col = column_name.lower()

        # DATE DETECTION
        if "date" in col:
            return "date"

        # IDENTIFIER DETECTION
        if "id" in col:
            return "identifier"

        # POSTAL CODE FIX
        if "postal" in col:
            return "dimension"

        # NUMERIC DETECTION
        if dtype in ["int64", "float64"]:

            if cardinality > 20:
                return "measure"

            return "dimension"

        # TEXT / DIMENSION DETECTION
        if dtype in ["object", "str"]:

            if cardinality <= 1000:
                return "dimension"

            return "text"

        return "unknown"

    def detect_table_type(self, columns):

        measure_count = len([
            c for c in columns
            if c["column_type"] == "measure"
        ])

        dimension_count = len([
            c for c in columns
            if c["column_type"] == "dimension"
        ])

        if measure_count >= 2:
            return "fact_table"

        if dimension_count >= 2:
            return "dimension_table"

        return "unknown"