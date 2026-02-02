class SectionAggregator:
    def __init__(self):
        self.buckets = {
            "Concepts": [], "Formulas": [], "Tricks": [], "Notes": [], "Practice": []
        }

    def add_video(self, json_data, vid_id):
        """Sorts a video's JSON output into buckets"""
        for key in self.buckets:
            if key in json_data and json_data[key]:
                # Add a marker so AI knows where this info came from
                entry = f"[Video {vid_id} Content]:\n{json_data[key]}"
                self.buckets[key].append(entry)

    def get_merged(self):
        """Joins all notes for each bucket"""
        result = {}
        for key, items in self.buckets.items():
            result[key] = "\n\n---NEXT VIDEO---\n\n".join(items)
        return result