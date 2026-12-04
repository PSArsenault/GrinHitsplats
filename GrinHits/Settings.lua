local _, H = ...
local panel, category
local resetDialog = 'GRINHITS_RESET_SETTINGS'

local function dismissPicker()
    local picker = ColorPickerFrame
    if picker and picker:IsShown() and picker:GetExtraInfo() == panel then
        picker.cancelFunc()
        picker:Hide()
    end
end

local function label(parent, value, x, y, font)
    local text = parent:CreateFontString(nil, 'OVERLAY', font or 'GameFontHighlight')
    text:SetPoint('TOPLEFT', x, y)
    text:SetText(value)
    return text
end

local function button(parent, title, x, y, width, onClick)
    local control = CreateFrame('Button', nil, parent, 'UIPanelButtonTemplate')
    control:SetPoint('TOPLEFT', x, y)
    control:SetSize(width, 26)
    control:SetText(title)
    control:SetScript('OnClick', onClick)
    return control
end

local function checkbox(parent, title, x, y, onChange)
    local control = CreateFrame('CheckButton', nil, parent, 'UICheckButtonTemplate')
    control:SetPoint('TOPLEFT', x, y)
    control:SetSize(28, 28)
    control.Text:SetFontObject(GameFontHighlight)
    control.Text:SetText(title)
    control:SetHitRectInsets(0, -math.ceil(control.Text:GetStringWidth()) - 4, 0, 0)
    control:SetScript('OnClick', function(self) onChange(self:GetChecked() and true or false) end)
    return control
end

local function percent(value)
    return ('%d%%'):format(math.floor(value * 100 + .5))
end

local function sizeSlider(parent, title, y, minimum, onChange, preview)
    local caption = label(parent, title, 4, y)
    local valueText = parent:CreateFontString(nil, 'OVERLAY', 'GameFontNormal')
    valueText:SetPoint('LEFT', caption, 'RIGHT', 8, 0)
    local slider = CreateFrame('Slider', nil, parent, 'OptionsSliderTemplate')
    slider:SetPoint('TOPLEFT', 6, y - 22)
    slider:SetSize(286, 16)
    slider:SetMinMaxValues(minimum, 2)
    slider:SetValueStep(.05)
    slider:SetObeyStepOnDrag(true)
    if slider.Low then slider.Low:SetText(percent(minimum)) end
    if slider.High then slider.High:SetText('200%') end
    slider:SetScript('OnValueChanged', function(_, value)
        onChange(value)
        valueText:SetText(percent(value))
    end)
    slider:HookScript('OnMouseUp', preview)
    return function(value, enabled)
        slider:SetValue(value)
        valueText:SetText(percent(value))
        slider:SetEnabled(enabled)
        local alpha = enabled and 1 or .5
        slider:SetAlpha(alpha)
        caption:SetAlpha(alpha)
        valueText:SetAlpha(alpha)
    end
end

local function appearanceControls(page, preview)
    label(page, 'Hitsplat style', 0, 0, 'GameFontNormal')
    local styles = {}
    local function refreshStyle()
        for id, control in pairs(styles) do
            local selected = id == GrinHitsDB.style
            control:SetEnabled(not selected)
            control.caption:SetTextColor(1, selected and .82 or 1, selected and .3 or 1)
        end
    end
    for index, entry in ipairs(H.styles) do
        local id, title = entry[1], entry[2]
        local control = button(page, '', (index - 1) * 82, -21, 81, function()
            H.SetStyle(id)
            refreshStyle()
            preview()
        end)
        control:SetHeight(32)
        local icon = control:CreateTexture(nil, 'ARTWORK')
        icon:SetTexture('Interface\\AddOns\\GrinHits\\' .. id .. 'Fill.tga', 'CLAMP', 'CLAMP', 'NEAREST')
        icon:SetVertexColor(.8, .08, .06)
        icon:SetSize(19, 19)
        icon:SetPoint('LEFT', 4, 0)
        control.caption = control:CreateFontString(nil, 'OVERLAY', 'GameFontHighlightSmall')
        control.caption:SetPoint('LEFT', 25, 0)
        control.caption:SetText(title)
        styles[id] = control
    end

    label(page, 'Hitsplat colors', 0, -66, 'GameFontNormal')
    local legend = CreateFrame('Frame', nil, page)
    legend:SetPoint('TOPLEFT', 3, -137)
    legend:SetSize(328, 40)
    local swatches = {}
    local function refreshSwatches()
        for key, swatch in pairs(swatches) do
            local color = H.GetPaletteColor(key)
            swatch:SetColorRGB(color[1], color[2], color[3])
        end
    end
    local function addSwatch(index, key, title)
        local x = (index - 1) % 4 * 82
        local y = -math.floor((index - 1) / 4) * 20
        local swatch = CreateFrame('Button', nil, legend, 'ColorSwatchTemplate')
        swatch:SetPoint('TOPLEFT', x, y)
        swatch.Text = label(swatch, title, 19, -2, 'GameFontHighlightSmall')
        swatch:SetHitRectInsets(0, -math.ceil(swatch.Text:GetStringWidth()) - 4, 0, 0)
        swatches[key] = swatch
        swatch:SetScript('OnClick', function()
            dismissPicker()
            local original = H.GetPaletteColor(key)
            local function apply(r, g, b)
                H.SetPaletteColor(key, r, g, b)
                swatch:SetColorRGB(r, g, b)
            end
            preview(key)
            local nextReplay = GetTime() + 1
            ColorPickerFrame:SetupColorPickerAndShow({
                r=original[1], g=original[2], b=original[3], hasOpacity=false, extraInfo=panel,
                swatchFunc=function()
                    apply(ColorPickerFrame:GetColorRGB())
                    local now = GetTime()
                    if now >= nextReplay then
                        nextReplay = now + 1
                        preview(key)
                    end
                end,
                cancelFunc=function() apply(original[1], original[2], original[3]) end,
            })
        end)
    end
    for index, school in ipairs(H.schools) do
        addSwatch(index, school.mask, school.name)
    end
    addSwatch(#H.schools + 1, 'critBorder', 'Crit border')
    local reset = button(page, 'Default', 252, -62, 75, function()
        dismissPicker()
        H.ResetColors()
        refreshSwatches()
        preview()
    end)
    reset:SetHeight(20)
    local schoolCheck = checkbox(page, 'Color all damage by spell school', 0, -85, function(value)
        H.SetDisplayOption('schoolColors', value)
        preview()
    end)
    label(page, 'Click a swatch to edit. Crit borders also apply to heals.', 3, -114, 'GameFontHighlightSmall')

    label(page, 'Size', 0, -193, 'GameFontNormal')
    local refreshSize = sizeSlider(page, 'Normal size', -216, .6, H.SetScale, preview)
    local refreshCrit = sizeSlider(page, 'Critical size relative to normal', -308, 1, function(value)
        H.SetCritSize(GrinHitsDB.largeCrits, value)
    end, preview)
    local larger = checkbox(page, 'Enlarge critical hits', 0, -275, function(value)
        H.SetCritSize(value, GrinHitsDB.critScale)
        refreshCrit(GrinHitsDB.critScale, value)
        preview()
    end)
    local zeroAvoids = checkbox(page, 'Show 0 for misses and avoids', 0, -368, function(value)
        H.SetDisplayOption('zeroAvoids', value)
        preview('avoid')
    end)
    label(page, 'Off shows the outcome, such as Miss, Resist or Dodge.', 4, -397, 'GameFontHighlightSmall')
    return function()
        refreshStyle()
        zeroAvoids:SetChecked(GrinHitsDB.zeroAvoids)
        schoolCheck:SetChecked(GrinHitsDB.schoolColors)
        refreshSwatches()
        larger:SetChecked(GrinHitsDB.largeCrits)
        refreshSize(GrinHitsDB.scale, true)
        refreshCrit(GrinHitsDB.critScale, GrinHitsDB.largeCrits)
    end
end

local function visibilityControls(page, updatePreview)
    local controls = {}
    local function refresh()
        local db = GrinHitsDB
        local enemies = db.target ~= 'off'
        controls.enemy:SetChecked(enemies)
        controls.friendly:SetChecked(db.friendly)
        controls.player:SetChecked(db.player)
        controls.body:SetChecked(db.selfAnchor == 'body')
        controls.body:SetEnabled(db.player)
        controls.body:SetAlpha(db.player and 1 or .5)
        controls.healing:SetChecked(db.healing)
        controls.otherFights:SetChecked(db.otherFights)
        controls.personalOnly:SetChecked(db.personalOnly)
        controls.personalOnly:SetEnabled(enemies)
        controls.personalOnly:SetAlpha(enemies and 1 or .5)
        controls.keepScrollingText:SetChecked(db.keepScrollingText)
        controls.useSolo:SetChecked(db.useSolo)
        controls.useParty:SetChecked(db.useParty)
        controls.useRaid:SetChecked(db.useRaid)
    end
    local function option(key, title, x, y)
        controls[key] = checkbox(page, title, x, y, function(value)
            H.SetDisplayOption(key, value)
            refresh()
            updatePreview()
        end)
    end
    label(page, 'Visibility', 0, 0, 'GameFontNormal')
    option('enemy', 'Enemies', 0, -21)
    option('friendly', 'Friendly units', 183, -21)
    option('player', 'My character', 0, -56)
    option('body', 'Prefer my nameplate over my portrait', 15, -83)
    option('healing', 'Healing', 183, -56)
    option('otherFights', "Show damage in other players' fights", 0, -149)
    option('personalOnly', 'Only my outgoing damage (experimental)', 0, -178)
    label(page, 'Matches swings, casts and Shadow Word: Pain ticks.', 4, -209, 'GameFontHighlightSmall')
    label(page, 'Shared targets can give ambiguous results.', 4, -225, 'GameFontHighlightSmall')
    option('keepScrollingText', 'Keep scrolling combat text', 0, -254)
    local help = label(page, 'Check this if you use a scrolling combat text addon and want its messages alongside hitsplats.', 4, -284, 'GameFontHighlightSmall')
    help:SetWidth(320)
    help:SetJustifyH('LEFT')
    label(page, 'Enable GrinHitsplats in', 0, -337, 'GameFontNormal')
    option('useSolo', 'Solo', 0, -359)
    option('useParty', 'Party', 100, -359)
    option('useRaid', 'Raid', 202, -359)
    label(page, 'Unchecked modes turn hitsplats off.', 4, -391, 'GameFontHighlightSmall')
    return refresh
end

local function previewControls(page)
    label(page, 'Preview', 0, 0, 'GameFontNormal')
    local canvas = CreateFrame('Frame', nil, page, 'BackdropTemplate')
    canvas:SetPoint('TOPLEFT', 0, -22)
    canvas:SetPoint('TOPRIGHT', 0, -22)
    canvas:SetHeight(258)
    canvas:SetClipsChildren(true)
    canvas:SetBackdrop({bgFile='Interface\\Buttons\\WHITE8X8'})
    canvas:SetBackdropColor(.06, .055, .05, .9)
    local hint = canvas:CreateFontString(nil, 'OVERLAY', 'GameFontHighlightSmall')
    hint:SetPoint('CENTER')
    local function play() H.PreviewInPanel(canvas) end
    local replay = button(page, 'Replay sample', 0, -287, 124, play)
    label(page, 'Test on nearby units', 0, -339, 'GameFontNormal')
    local test = button(page, 'Test once', 0, -362, 124, function() SlashCmdList.GRINHITS('test') end)
    local repeatCheck = checkbox(page, 'Repeat until settings close', 0, -395, H.SetTestMode)
    return function(firstSchool)
        local db = GrinHitsDB
        local canPlay = db.enabled and (db.player or db.friendly or db.target ~= 'off')
        replay:SetEnabled(canPlay)
        test:SetEnabled(canPlay and H.IsActive())
        repeatCheck:SetEnabled(canPlay and H.IsActive())
        repeatCheck:SetChecked(H.testMode or false)
        hint:SetText(db.enabled and 'Enable a unit to preview hitsplats.' or 'GrinHitsplats is turned off.')
        hint:SetShown(not canPlay)
        if canPlay and not H.testMode then H.PreviewInPanel(canvas, firstSchool) end
    end
end

function H.CreateSettings()
    if panel then return end
    panel = CreateFrame('Frame', nil, UIParent)
    panel:Hide()
    label(panel, 'GrinHitsplats', 16, -16, 'GameFontNormalLarge')
    local sidebar = CreateFrame('Frame', nil, panel)
    sidebar:SetPoint('TOPLEFT', 374, -54)
    sidebar:SetPoint('BOTTOMRIGHT', -16, 12)
    local updatePreview = previewControls(sidebar)

    local scroll = CreateFrame('ScrollFrame', nil, panel, 'ScrollFrameTemplate')
    scroll:SetPoint('TOPLEFT', 16, -54)
    scroll:SetPoint('BOTTOMLEFT', 16, 12)
    scroll:SetWidth(332)
    scroll.ScrollBar:SetHideIfUnscrollable(true)
    local options = CreateFrame('Frame', nil, scroll)
    options:SetSize(332, 848)
    scroll:SetScrollChild(options)
    local refreshAppearance = appearanceControls(options, updatePreview)
    local visibility = CreateFrame('Frame', nil, options)
    visibility:SetPoint('TOPLEFT', 0, -433)
    visibility:SetSize(332, 415)
    local refreshVisibility = visibilityControls(visibility, updatePreview)
    local function refresh()
        refreshAppearance()
        refreshVisibility()
        updatePreview()
    end
    StaticPopupDialogs[resetDialog] = {
        text='Restore all GrinHitsplats settings and colors to their defaults?',
        button1='Reset settings', button2=CANCEL, timeout=0, whileDead=true, hideOnEscape=true,
        OnAccept=function()
            dismissPicker()
            H.ResetSettings()
            refresh()
        end,
    }
    local reset = button(panel, 'Reset settings', 0, 0, 118, function()
        dismissPicker()
        StaticPopup_Show(resetDialog)
    end)
    reset:ClearAllPoints()
    reset:SetPoint('TOPRIGHT', -16, -12)
    panel:SetScript('OnShow', refresh)
    H.RefreshGroupSettings = function()
        if panel:IsVisible() then refresh() end
    end
    panel:SetScript('OnHide', function()
        dismissPicker()
        StaticPopup_Hide(resetDialog)
        H.SetTestMode(false)
    end)
    if Settings and Settings.RegisterCanvasLayoutCategory then
        category = Settings.RegisterCanvasLayoutCategory(panel, 'GrinHitsplats')
        Settings.RegisterAddOnCategory(category)
    end
end

function H.OpenSettings()
    H.CreateSettings()
    if category then Settings.OpenToCategory(category:GetID()) end
end
