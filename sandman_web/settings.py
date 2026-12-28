"""Implements the settings webpage."""

import operator
import pathlib

import flask
import sandman_core.controls as controls

blueprint = flask.Blueprint(
    "settings",
    __name__,
    template_folder="templates",
    static_folder="static",
)


@blueprint.route("/settings", methods=["GET", "POST"])
def home() -> str:
    """Implement the route for the settings page."""
    if flask.request.method == "POST":
        name_list = flask.request.form.getlist("name")
        moving_duration_list = flask.request.form.getlist("moving_duration")
        cool_down_duration_list = flask.request.form.getlist(
            "cool_down_duration"
        )
        up_gpio_line_list = flask.request.form.getlist("up_gpio_line")
        down_gpio_line_list = flask.request.form.getlist("down_gpio_line")

        # Combine the lists into configs.
        _config_list = [
            {
                "name": name,
                "movingDuration": moving_duration,
                "coolDownDuration": cool_down_duration,
                "upGPIOLine": up_gpio_line,
                "downGPIOLine": down_gpio_line,
            }
            for (
                name,
                moving_duration,
                cool_down_duration,
                up_gpio_line,
                down_gpio_line,
            ) in zip(
                name_list,
                moving_duration_list,
                cool_down_duration_list,
                up_gpio_line_list,
                down_gpio_line_list,
                strict=False,
            )
        ]

    control_path = pathlib.Path(
        str(flask.current_app.config["BASE_DIR"]) + "/controls"
    )

    # Make a list of control configurations.
    unsorted_controls = []

    for config_path in control_path.glob("*.ctl"):
        # Try loading the control config.
        config = controls.ControlConfig.parse_from_file(str(config_path))

        if config.is_valid() == False:
            continue

        unsorted_controls.append(config.get_as_json())

    # Sort them by name.
    sorted_controls = sorted(
        unsorted_controls, key=operator.itemgetter("name")
    )

    return flask.render_template("settings.html", controls=sorted_controls)
