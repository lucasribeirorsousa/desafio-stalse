from __future__ import annotations
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

logger = logging.getLogger(__name__)

class MetricsService:
    """
    Service specialized in extracting and filtering metrics.
    """
    def __init__(self, metrics_path: str) -> None:
        self.metrics_path = Path(metrics_path)

    def _read_data(self) -> List[Dict[str, Any]]:
        """
        Reads the Parquet file from disk.
        """
        if not self.metrics_path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado em: {self.metrics_path}")
        df = pd.read_parquet(self.metrics_path)
        return df.to_dict(orient="records")

    def query(
        self,
        limit: Optional[int] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Executes business logic for filtering and formatting metrics.

        The 'tickets_per_day' metric is dynamically filtered by date.
        The 'top_categories' metric returns the historical total (global ranking).

        Args:
            limit: Number of records to truncate the lists (optional).
            date_from: Start date in ISO format (YYYY-MM-DD).
            date_to: End date in ISO format (YYYY-MM-DD).

        Returns:
            Dict containing 'tickets_per_day' and 'top_categories' keys.
        """
        data = self._read_data()
        
        filtered_data = []
        for r in data:
            dt = str(r.get("date"))[:10] if r.get("date") else None
            if dt:
                if date_from and dt < date_from: continue
                if date_to and dt > date_to: continue
            filtered_data.append(r)

        tickets = [r for r in filtered_data if r.get("metric") == "tickets_per_day"]
        tickets = sorted(tickets, key=lambda x: str(x.get("date")))
        if limit:
            tickets = tickets[-limit:]

        top = [r for r in data if r.get("metric") == "top_categories"]
        top = sorted(top, key=lambda x: x.get("count", 0), reverse=True)

        return {
            "tickets_per_day": [
                {"date": str(r.get("date")), "count": r.get("count")} 
                for r in tickets
            ],
            "top_categories": [
                {"category": r.get("category"), "count": r.get("count")} 
                for r in top
            ]
        }