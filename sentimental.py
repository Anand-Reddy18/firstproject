from textblob import TextBlob

# Define emotion keywords
emotion_keywords = {
    "positive": ["happy", "love", "amazing", "wonderful", "excited", "joy", "proud", "grateful"],
    "negative": ["worst", "bad", "sad", "angry", "furious", "frustrated", "disappointed", "terrifying"],
    "neutral": ["okay", "fine", "average", "confused", "normal"]
}

# Function to analyze sentiment with keywords
def analyze_sentiment(text):
    text_lower = text.lower()
    
    # Check keywords first
    for emotion, keywords in emotion_keywords.items():
        for word in keywords:
            if word in text_lower:
                return emotion.capitalize()
    
    # Fallback to TextBlob polarity
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    if polarity > 0:
        return "Positive"
    elif polarity < 0:
        return "Negative"
    else:
        return "Neutral"

# Loop for user input
print("Enter text to analyze sentiment (type 'done' to finish):")
while True:
    user_text = input("> ")
    if user_text.lower() == "done":
        break
    sentiment = analyze_sentiment(user_text)
    print(f"Sentiment: {sentiment}\n")
