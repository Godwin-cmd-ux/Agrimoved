"""USSD simulator for feature phones."""

from flask import Blueprint, render_template, request

ussd_bp = Blueprint("ussd", __name__, url_prefix="/ussd")


@ussd_bp.route("/simulator", methods=["GET", "POST"])
def simulator():
    """Render a deterministic USSD menu simulator."""
    response = None
    text = ""
    if request.method == "POST":
        text = request.form.get("text", "")
        response = build_ussd_response(text)
    return render_template("ussd/simulator.html", response=response, text=text)


def build_ussd_response(text):
    """Return a USSD response for the supplied menu text."""
    if not text:
        return "CON AgriMove AI\n1. Bei za Soko\n2. Omba Usafiri\n3. Tafuta Hifadhi"
    if text == "1":
        return "END Bei za leo zinapatikana kwenye /market/prices"
    if text == "2":
        return "END Ombi la usafiri limepokelewa. Wakala atawasiliana nawe."
    if text == "3":
        return "END Hifadhi iliyo karibu inaonekana kwenye /storage/hifadhi-yangu"
    return "END Chaguo si sahihi. Jaribu tena."
