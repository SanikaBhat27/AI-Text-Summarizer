from transformers import pipeline

# Load summarization pipeline
summarizer = pipeline("summarization", model="t5-small")

# Input text
text = input("Enter text to summarize: ")

# Generate summary
summary = summarizer(text, max_length=80, min_length=30, do_sample=False)

print("\n🔹 Summary:\n", summary[0]['summary_text'])
