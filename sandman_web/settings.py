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
        down_gpio_line_list = flask.request.form.getlist("down_gpio_line")
        up_gpio_line_list = flask.request.form.getlist("up_gpio_line")
        cool_down_duration_list = flask.request.form.getlist(
            "cool_down_duration"
        )

        # Combine the lists into configs.
        config_json_list = [
            {
                "name": name,
                "upGPIOLine": up_gpio_line,
                "downGPIOLine": down_gpio_line,
                "movingDurationMS": moving_duration,
                "coolDownDurationMS": cool_down_duration,
            }
            for (
                name,
                up_gpio_line,
                down_gpio_line,
                moving_duration,
                cool_down_duration,
            ) in zip(
                name_list,
                up_gpio_line_list,
                down_gpio_line_list,
                moving_duration_list,
                cool_down_duration_list,
                strict=False,
            )
        ]

        for config_json in config_json_list:
            config = controls.ControlConfig()

            config.load_from_json(config_json, "settings page")

            if config.is_valid() == False:
                continue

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
