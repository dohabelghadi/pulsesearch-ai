# Power BI reporting
1. Run the demo or live mode locally and download the Power BI CSV. Synthetic example: [sample.csv](sample.csv).
2. In Power BI Desktop create a Text parameter named CsvPath, set it to the absolute path of the CSV.
3. Create a blank query named Posts, open Advanced Editor, and paste PowerQuery.m.
4. Create measures individually from Measures.dax.
5. Build pages:
   - Overview: total, positive/neutral/negative cards; donut by sentiment; bar by language.
   - Analysis: category counts, sentiment by category, engagement, and post table.
   - Insights: filter by search_topic/mode, unknown labels, valid labels, and engagement.
6. Keep tweet_id as Text. Unknown labels have a null sentiment score; confidence is a model self-estimate and blank in demo mode.
7. Replace the CSV at the same path and Refresh. If reusing your original report locally, update the source path, remove dependencies on translated_text and refresh it. This project does not translate posts.

The original PBIX contains an embedded cached DataModel from real posts, so it is deliberately omitted from the shareable ZIP.
Do not upload that PBIX to a public repository without checking or replacing cached data.
The Power Query/DAX files are provided for reconstruction; Power BI Desktop rendering and refresh were not tested in this environment.
