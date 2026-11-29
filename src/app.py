"""Flask-käyttöliittymä varastoille."""

import math
import os
import secrets

from flask import Flask, abort, flash, redirect, render_template, request, url_for

from varasto import Varasto


def create_app():
    """Luo varastosovelluksen."""
    application = Flask(__name__)
    application.config["SECRET_KEY"] = (
        os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    )
    varastot = []

    def render_index(error=None, name="", capacity=""):
        return render_template(
            "index.html",
            varastot=varastot,
            error=error,
            name=name,
            capacity=capacity,
        )

    @application.get("/")
    def index():
        return render_index()

    @application.post("/varastot")
    def create_warehouse():
        name = request.form.get("nimi", "").strip()
        capacity = request.form.get("tilavuus", "").strip()
        try:
            parsed_capacity = float(capacity)
        except ValueError:
            parsed_capacity = 0

        if not name or not math.isfinite(parsed_capacity) or parsed_capacity <= 0:
            return render_index("Anna nimi ja positiivinen tilavuus.", name, capacity), 400

        varastot.append({"nimi": name, "varasto": Varasto(parsed_capacity)})
        return redirect(url_for("index"))

    @application.post("/varastot/<int:varasto_id>/<toiminto>")
    def update_stock(varasto_id, toiminto):
        if toiminto not in {"lisaa", "ota"}:
            abort(404)
        if varasto_id >= len(varastot):
            abort(404)

        maara = request.form.get("maara", "").strip()
        try:
            parsed_amount = float(maara)
        except ValueError:
            parsed_amount = -1

        if not math.isfinite(parsed_amount) or parsed_amount < 0:
            return render_index("Anna kelvollinen määrä (vähintään 0)."), 400

        varasto = varastot[varasto_id]["varasto"]
        saldo_ennen = varasto.saldo
        if toiminto == "lisaa":
            varasto.lisaa_varastoon(parsed_amount)
            muutos = varasto.saldo - saldo_ennen
            if muutos < parsed_amount:
                flash(f"Varastoon mahtui vain {muutos}.")
            else:
                flash(f"Varastoon lisättiin {muutos}.")
        else:
            varasto.ota_varastosta(parsed_amount)
            muutos = saldo_ennen - varasto.saldo
            if muutos < parsed_amount:
                flash(f"Varastosta saatiin vain {muutos}.")
            else:
                flash(f"Varastosta otettiin {muutos}.")
        return redirect(url_for("index"))

    return application


app = create_app()


if __name__ == "__main__":
    app.run()
