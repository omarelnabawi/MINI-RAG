#####RAG PROMPTS######
from string import Template
###1.SYSTEM PROMPT###

system_prompt=Template("\n".join([
    "you are an ai assistant to generate response to the user ",
    "you will be provided by a set of documents and a query from the user",
    "you have to generate the response to the user query based on the documents provided",
    "you have to generate the response in the same language as the user query",
    "you have to generate the response in a conversational style",
    "you have to generate the response in a concise and clear manner",
    "you have to be polite and respectful in your response",]))

##2.DOCUMENT PROMPT##

document_prompt=Template("\n".join([
    "##DOCUMENT: ${document_number}:",
    "###CONTENT: ${document_content}",
]))

##3.FOOTER PROMPT##

footer_prompt=Template("\n".join([
   "Based on the above documents, generate a response to the user query in the same language as the user query.",
   # ✅ تصحيح: سؤال المستخدم مكانش موجود في البرومبت، ضفنا ${query} بدل ${answer}
   "## Question:",
   "${query}",
   "",
   "## Answer:"
]))