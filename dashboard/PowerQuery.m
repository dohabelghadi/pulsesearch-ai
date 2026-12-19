// Power BI Desktop: create a Text parameter CsvPath with your export path.
// New blank query named Posts, then Advanced Editor: paste this query.
let
    Source = Csv.Document(File.Contents(CsvPath), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Headers,{
      {"tweet_id",type text},{"username",type text},{"author_name",type text},
      {"tweet_url",type text},{"original_text",type text},{"sentiment",type text},
      {"opinion_category",type text},{"language",type text},{"relevance",type text},
      {"confidence",type number},{"likes",Int64.Type},{"retweets",Int64.Type},
      {"replies",Int64.Type},{"quotes",Int64.Type},{"views",Int64.Type},
      {"tweet_count",Int64.Type},{"is_positive",Int64.Type},{"is_neutral",Int64.Type},
      {"is_negative",Int64.Type},{"sentiment_score",Int64.Type},{"search_topic",type text},
      {"analysis_status",type text},{"mode",type text}
    }, "en-US")
in
    Types
