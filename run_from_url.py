import sys
from scraper import scrape_reviews
from model import load_models, classify_reviews


def run(url):
    print(f"Scraping reviews from: {url}")
    df = scrape_reviews(url)
    if df.empty:
        print("No reviews found or scraping failed.")
        return

    reviews = df.to_dict(orient='records')

    try:
        w2v, svm = load_models()
    except Exception as e:
        print(f"Failed to load models: {e}")
        return

    preds = classify_reviews(reviews, w2v, svm)
    df['prediction'] = preds

    # Summarize results
    total = len(df)
    fake_count = int((df['prediction'] == 1).sum()) if 'prediction' in df.columns else 0
    real_count = total - fake_count

    print(f"Total reviews analyzed: {total}")
    print(f"Predicted fake: {fake_count}")
    print(f"Predicted real: {real_count}")

    # Print first few classified reviews
    print('\nSample results:')
    for i, row in df.head(10).iterrows():
        print(f"- Rating: {row.get('Rating')}, Pred: {row.get('prediction')}, Text: {row.get('Review Text')[:200]}")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python run_from_url.py <product_url>')
    else:
        run(sys.argv[1])
