
from core.bulk_processor import BulkProcessor


records = [

    {
        "Bene Name": "Test Customer One",
        "Amount": "90000",
        "Date & Time": "16/12/2026 18:00:00",
        "Mobile": "XXXXXXXXXX",
        "UTR": "DEMO-UTR-1",
        "Order ID": "DEMO-ORDER-1",
    },

    {
        "Bene Name": "",
        "Amount": "50000",
    },

    {
        "Bene Name": "Test Customer Two",
        "Amount": "75000",
        "Date & Time": "16/12/2026 18:10:00",
        "UTR": "DEMO-UTR-2",
    },

    {
        "Bene Name": "   ",
        "Amount": "20000",
    },

    {
        "Bene Name": "Test Customer One",
        "Amount": "40000",
        "Date & Time": "16/12/2026 18:20:00",
    },
]


def show_progress(summary):

    print(
        f"Processed: "
        f"{summary['processed']}/"
        f"{summary['total']}"
        f" | Generated: {summary['successful']}"
        f" | Skipped: {summary['skipped']}"
        f" | Failed: {summary['failed']}"
    )


processor = BulkProcessor()

result = processor.process(

    records=records,

    output_folder="output/test_bulk",

    progress_callback=show_progress,
)

print("\n" + "=" * 50)
print("BULK GENERATION COMPLETED")
print("=" * 50)

print("Total:", result["total"])
print("Generated:", result["successful"])
print("Skipped:", result["skipped"])
print("Failed:", result["failed"])
print("Output:", result["output_folder"])

if result["errors"]:

    print("\nErrors:")

    for error in result["errors"]:

        print(error)
