import re


class Reranker:
    def rerank(self, query: str, chunks: list[dict]) -> list[dict]:
        query_keywords = self._extract_keywords(query)

        for chunk in chunks:
            score = chunk.get("distance", 1.0)
            content = chunk.get("content", "")
            doc_type = chunk.get("metadata", {}).get("doc_type", "")

            keyword_score = sum(1 for kw in query_keywords if kw in content)
            score -= keyword_score * 0.05

            doc_type_weight = {
                "招生简章": 0,
                "专业目录": 0,
                "考试大纲": 0.01,
                "复试办法": 0.01,
                "讲义": 0.03,
                "笔记": 0.05,
            }
            score += doc_type_weight.get(doc_type, 0.03)

            chunk["_score"] = score

        chunks.sort(key=lambda c: c.get("_score", 1.0))
        return chunks

    def _extract_keywords(self, text: str) -> list[str]:
        keywords = []
        patterns = [
            r'招生简章|专业目录|考试大纲|复试办法|报录比|分数线|招生人数',
            r'政治|英语|数学|专业课|计算机|教育学|心理学|法硕|金融|管理|医学',
            r'初试|复试|调剂|推免|报名|考试科目',
            r'[一-鿿]{2,4}大学',
        ]
        for p in patterns:
            keywords.extend(re.findall(p, text))
        return keywords
