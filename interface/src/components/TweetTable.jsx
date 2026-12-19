import React, { useState } from "react";
import { ExternalLink, MessageCircle, Repeat2, Heart } from "lucide-react";
import { hashtagsFrom } from "../utils/exporters";

export default function TweetTable({ rows = [] }) {
  const [limit, setLimit] = useState(20);
  const visible = rows.slice(0, limit);
  return (
    <div className="tweetList">
      {visible.map((row, i) => {
        const tags = hashtagsFrom(row.tweet_text || row.original_text || "");
        const engagement = (Number(row.likes) || 0) + (Number(row.retweets) || 0) + (Number(row.replies) || 0) + (Number(row.quotes) || 0);
        return (
          <article className="tweetCard" key={row.tweet_id || i}>
            <div className="tweetAuthor"><strong>@{row.username || "unknown"}</strong><span>{row.author_name || ""}</span></div>
            <p>{row.tweet_text || row.original_text}</p>
            <div className="tweetMeta">
              <span className={`pill ${row.sentiment}`}>{row.sentiment || "unknown"}</span>
              <span className="chip">{row.opinion_category || "general_discussion"}</span>
              <span className="chip"><Heart size={13}/>{row.likes || 0}</span>
              <span className="chip"><Repeat2 size={13}/>{row.retweets || 0}</span>
              <span className="chip"><MessageCircle size={13}/>{row.replies || 0}</span>
              <span className="chip">engagement {engagement}</span>
              {row.tweet_url && <a className="chip" href={row.tweet_url} target="_blank" rel="noreferrer"><ExternalLink size={13}/> open</a>}
            </div>
            {!!tags.length && <div className="tagRow">{tags.map(tag => <span className="chip tiny" key={tag}>{tag}</span>)}</div>}
          </article>
        );
      })}
      {limit < rows.length && <button className="secondaryBtn wide" onClick={() => setLimit(limit + 20)}>Show more tweets</button>}
    </div>
  );
}
