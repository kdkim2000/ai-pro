<%
' ============================================================
' Classic ASP 인트라넷 리포트 (VBScript + 임베디드 SQL, 파서 미공개 —
' 정규식/고정크기 fallback 청킹 대상, docs/ARCHITECTURE.md AD-014 참조)
' 품질검사 불량 유형별 통계 리포트 (CR-2607-009 근거 코드)
' repo: repo-intranet-asp
' ============================================================
Dim conn, rs, sql
Set conn = Server.CreateObject("ADODB.Connection")
conn.Open Application("OracleConnStr")

' CR-2609-009 전환 전까지는 defect_type이 자유 텍스트라 집계 편차가 발생할 수 있음
sql = "SELECT defect_type, COUNT(*) AS cnt FROM QUALITY_INSPECTION " & _
      "GROUP BY defect_type ORDER BY cnt DESC"
Set rs = conn.Execute(sql)
%>
<html>
<body>
<h1>품질검사 불량 유형 통계</h1>
<table border="1">
<tr><th>불량유형</th><th>건수</th></tr>
<% Do While Not rs.EOF %>
  <tr><td><%= rs("defect_type") %></td><td><%= rs("cnt") %></td></tr>
<%   rs.MoveNext
   Loop %>
</table>
</body>
</html>
<%
rs.Close
conn.Close
Set rs = Nothing
Set conn = Nothing
%>
