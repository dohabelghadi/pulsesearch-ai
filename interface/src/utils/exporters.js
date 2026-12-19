// CSV and JSON exports are served by the backend; keep only the display helper.
export function hashtagsFrom(text = "") {
  return Array.from(new Set(text.match(/#[\p{L}\p{N}_]+/gu) || []));
}
