
from decimal import Decimal, ROUND_HALF_UP


class GSTCalculator:

    @staticmethod
    def money(value):

        return Decimal(str(value)).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

    @classmethod
    def calculate(
        cls,
        amount,
        gst_rate,
        convenience_fee=0,
        gst_inclusive=True,
    ):

        amount = cls.money(amount)

        rate = Decimal(str(gst_rate))

        fee = cls.money(convenience_fee)

        if not all(
            value.is_finite()
            for value in (amount, rate, fee)
        ):
            raise ValueError("Invalid numeric value")

        if amount < 0:
            raise ValueError("Invalid amount")

        if not 0 <= rate <= 100:
            raise ValueError("Invalid GST rate")

        if fee < 0:
            raise ValueError("Invalid convenience fee")

        if gst_inclusive:

            if fee > amount:
                raise ValueError(
                    "Fee cannot exceed total amount"
                )

            taxable_total = amount - fee

            subtotal = cls.money(
                taxable_total / (1 + rate / 100)
            )

            gst_amount = taxable_total - subtotal

            total = amount

        else:

            subtotal = amount

            gst_amount = cls.money(
                subtotal * rate / 100
            )

            total = subtotal + gst_amount + fee

        return {
            "subtotal": f"{subtotal:.2f}",
            "convenience_fee": f"{fee:.2f}",
            "gst_amount": f"{gst_amount:.2f}",
            "total": f"{total:.2f}",
        }
