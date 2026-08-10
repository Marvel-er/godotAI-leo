@tool
extends Control


## Smart Search Dock Panel
## 智能搜索工具面板 - 集成Godot编辑器的智能搜索功能

const SEARCH_API_URL := "http://localhost:8000/api/search/"


# UI 节点引用
var search_edit: LineEdit
var search_button: Button
var results_list: ItemList
var source_links: RichTextLabel
var intent_label: RichTextLabel
var status_label: Label

# HTTP 请求节点
var http_request: HTTPRequest


func _enter_tree() -> void:
	_build_ui()
	_setup_http_request()
	_connect_signals()
	_print("Smart Search dock initialized")


func _exit_tree() -> void:
	_cleanup()
	_print("Smart Search dock removed")


func _build_ui() -> void:
	# 主容器
	var main_vbox := VBoxContainer.new()
	main_vbox.set_anchors_preset(Control.PRESET_FULL_RECT)
	main_vbox.add_theme_constant_override("separation", 8)
	add_child(main_vbox)

	# 搜索输入区域
	var search_hbox := HBoxContainer.new()
	search_hbox.add_theme_constant_override("separation", 4)
	main_vbox.add_child(search_hbox)

	# 搜索编辑框
	search_edit = LineEdit.new()
	search_edit.placeholder_text = "输入搜索关键词..."
	search_edit.expand_icon = true
	search_edit.custom_minimum_size = Vector2(200, 28)
	search_hbox.add_child(search_edit)

	# 搜索按钮
	search_button = Button.new()
	search_button.text = "搜索"
	search_button.custom_minimum_size = Vector2(60, 28)
	search_hbox.add_child(search_button)

	# 分隔线
	var separator := HSeparator.new()
	separator.add_theme_constant_override("separation", 4)
	main_vbox.add_child(separator)

	# 状态和意图分析区域
	var info_vbox := VBoxContainer.new()
	info_vbox.add_theme_constant_override("separation", 2)
	main_vbox.add_child(info_vbox)

	# 状态标签
	status_label = Label.new()
	status_label.text = "就绪"
	status_label.add_theme_color_override("font_color", Color(0.6, 0.6, 0.6))
	status_label.add_theme_font_size_override("font_size", 11)
	info_vbox.add_child(status_label)

	# 意图分析标签
	intent_label = RichTextLabel.new()
	intent_label.bbcode_enabled = true
	intent_label.fit_content = true
	intent_label.scroll_active = false
	intent_label.custom_minimum_size = Vector2(0, 30)
	intent_label.add_theme_color_override("default_color", Color(0.8, 0.8, 0.8))
	intent_label.add_theme_font_size_override("normal_font_size", 11)
	info_vbox.add_child(intent_label)

	# 分隔线
	var separator2 := HSeparator.new()
	separator2.add_theme_constant_override("separation", 4)
	main_vbox.add_child(separator2)

	# 结果列表
	results_list = ItemList.new()
	results_list.custom_minimum_size = Vector2(0, 150)
	results_list.expand_icon = true
	results_list.allow_reselect = true
	results_list.select_mode = ItemList.SELECT_SINGLE
	results_list.add_theme_font_size_override("font_size", 12)
	main_vbox.add_child(results_list)

	# 分隔线
	var separator3 := HSeparator.new()
	separator3.add_theme_constant_override("separation", 4)
	main_vbox.add_child(separator3)

	# 来源链接区域
	source_links = RichTextLabel.new()
	source_links.bbcode_enabled = true
	source_links.fit_content = true
	source_links.scroll_active = false
	source_links.custom_minimum_size = Vector2(0, 50)
	source_links.add_theme_color_override("default_color", Color(0.7, 0.7, 0.7))
	source_links.add_theme_font_size_override("normal_font_size", 11)
	source_links.meta_underlined = true
	main_vbox.add_child(source_links)


func _setup_http_request() -> void:
	http_request = HTTPRequest.new()
	http_request.accept_gzip = false
	add_child(http_request)


func _connect_signals() -> void:
	# 按钮点击信号
	search_button.pressed.connect(_on_search_button_pressed)

	# 编辑框回车信号
	search_edit.text_submitted.connect(_on_search_text_submitted)

	# 列表项选择信号
	results_list.item_selected.connect(_on_results_item_selected)

	# 链接点击信号
	source_links.meta_clicked.connect(_on_source_meta_clicked)

	# HTTP请求完成信号
	http_request.request_completed.connect(_on_request_completed)


func _on_search_button_pressed() -> void:
	var query: String = search_edit.text.strip_edges()
	if query.is_empty():
		_set_status("请输入搜索内容")
		return

	_perform_search(query)


func _on_search_text_submitted(_text: String) -> void:
	_on_search_button_pressed()


func _perform_search(query: String) -> void:
	_set_status("搜索中: %s" % query)
	_clear_results()

	var request_body := {
		"query": query,
		"max_results": 10
	}

	var json_string := JSON.stringify(request_body)
	var error := http_request.request(
		SEARCH_API_URL,
		["Content-Type: application/json"],
		HTTPClient.METHOD_POST,
		json_string
	)

	if error != OK:
		_set_status("请求失败: 错误代码 %d" % error)
		_print("Failed to send request: %d" % error)


func _on_request_completed(
	result: int,
	response_code: int,
	headers: PackedStringArray,
	body: PackedByteArray
) -> void:
	if response_code != 200:
		_set_status("搜索失败: HTTP %d" % response_code)
		_print("Request failed with response code: %d" % response_code)
		return

	var json := JSON.new()
	var parse_error := json.parse(body.get_string_from_utf8())

	if parse_error != OK:
		_set_status("解析响应失败")
		_print("JSON parse error: %d" % parse_error)
		return

	var response: Variant = json.data
	if response is Dictionary:
		_display_results(response)


func _display_results(response: Dictionary) -> void:
	# 显示意图分析
	if response.has("intent"):
		var intent: Dictionary = response["intent"]
		var intent_text := ""

		if intent.has("type"):
			intent_text += "[b]意图类型:[/b] %s\n" % intent["type"]

		if intent.has("confidence"):
			var confidence: float = float(intent["confidence"])
			intent_text += "[b]置信度:[/b] %.1f%%\n" % (confidence * 100.0)

		if intent.has("keywords"):
			var keywords: Array = intent["keywords"]
			if not keywords.is_empty():
				intent_text += "[b]关键词:[/b] %s" % ", ".join(PackedStringArray(keywords))

		intent_label.text = intent_text
		intent_label.visible = not intent_text.is_empty()

	# 显示搜索结果
	if response.has("results"):
		var results: Array = response["results"]

		if results.is_empty():
			_set_status("未找到相关结果")
			return

		for result_data in results:
			if not result_data is Dictionary:
				continue

			var title: String = result_data.get("title", "无标题")
			var snippet: String = result_data.get("snippet", "")
			var relevance: float = float(result_data.get("relevance", 0.0))

			var short_snippet: String = snippet.substr(0, mini(100, snippet.length()))
			var display_text := "%s\n[font_size=10][color=#888888]%s[/color] (相关度: %.0f%%)[/font_size]" % \
				[title, short_snippet, relevance * 100.0]

			results_list.add_item(display_text)
			results_list.set_item_metadata(results_list.item_count - 1, result_data)

		_set_status("找到 %d 条结果" % results.size())

	# 显示来源链接
	if response.has("sources"):
		var sources: Array = response["sources"]
		var links_text := "[b]来源:[/b]\n"

		for source in sources:
			if not source is Dictionary:
				continue

			var name: String = source.get("name", "未知来源")
			var url: String = source.get("url", "")

			if not url.is_empty():
				links_text += "[url=%s]%s[/url]\n" % [url, name]

		source_links.text = links_text
		source_links.visible = true


func _on_results_item_selected(index: int) -> void:
	var metadata: Variant = results_list.get_item_metadata(index)

	if metadata is Dictionary and metadata.has("url"):
		var url: String = metadata["url"]
		_print("Opening URL: %s" % url)
		OS.shell_open(url)


func _on_source_meta_clicked(meta: Variant) -> void:
	var url: String = str(meta)
	if not url.is_empty():
		_print("Opening source URL: %s" % url)
		OS.shell_open(url)


func _set_status(text: String) -> void:
	if status_label:
		status_label.text = text


func _clear_results() -> void:
	if results_list:
		results_list.clear()

	if intent_label:
		intent_label.text = ""

	if source_links:
		source_links.text = ""
		source_links.visible = false


func _cleanup() -> void:
	if http_request:
		http_request.queue_free()


func _print(msg: String) -> void:
	if Engine.is_editor_hint():
		print_rich("[Smart Search] %s" % msg)
