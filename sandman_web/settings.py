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


def _check_and_convert_form_ints(output_list: list[int], list_id: str) -> bool:
    """Check a form list for integers and convert them from strings."""
    all_valid = True
    input_list = flask.request.form.getlist(list_id)

    for input_item in input_list:
        try:
            integer = int(input_item)

        except (TypeError, ValueError):
            all_valid = False

        output_list.append(integer)

    return all_valid


def _handle_controls_post() -> bool:
    """Handle a post event for the controls form."""
    name_list = flask.request.form.getlist("name")
    up_gpio_line_list = flask.request.form.getlist("up_gpio_line")
    cool_down_duration_list = flask.request.form.getlist("cool_down_duration")

    # Convert all of the integer inputs.
    down_gpio_line_list: list[int] = []
    if (
        _check_and_convert_form_ints(down_gpio_line_list, "down_gpio_line")
        == False
    ):
        return False

    moving_duration_list: list[int] = []
    if (
        _check_and_convert_form_ints(moving_duration_list, "moving_duration")
        == False
    ):
        return False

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

    return True


@blueprint.route("/settings", methods=["GET", "POST"])
def home() -> str:
    """Implement the route for the settings page."""
    if flask.request.method == "POST":
        _handle_controls_post()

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
