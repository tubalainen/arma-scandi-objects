// Game Master: a tab of our own, "Swedish Objects", in the content browser.
// Everything is added from script. No game prefab is overridden, so the mod can run next to other
// mods that change the Game Master (SFP Objects overrides EditorModeEdit.et, for example).
// Installed by tools\gm\run_gm.py; the list itself is Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf.

modded enum EEditableEntityLabel
{
	SO_SVENSKA_OBJEKT = 401100
}

// ---- the list of placeable prefabs, after the game's own (same order on server and clients)
modded class SCR_PlacingEditorComponentClass
{
	static const ResourceName SO_REGISTRY = "{5A0C8E11D7B34F01}Configs/Editor/PlaceableEntities/SkandinaviskaObjekt.conf";

	void SCR_PlacingEditorComponentClass(IEntityComponentSource componentSource, IEntitySource parentSource, IEntitySource prefabSource)
	{
		if (!m_Registries)
			return;

		Resource res = BaseContainerTools.LoadContainer(SO_REGISTRY);
		if (!res || !res.IsValid())
		{
			Print("[SkandinaviskaObjekt] registry not found: " + SO_REGISTRY, LogLevel.ERROR);
			return;
		}
		SCR_PlaceableEntitiesRegistry registry = SCR_PlaceableEntitiesRegistry.Cast(BaseContainerTools.CreateInstanceFromContainer(res.GetResource().ToBaseContainer()));
		if (!registry)
		{
			Print("[SkandinaviskaObjekt] registry is not an SCR_PlaceableEntitiesRegistry", LogLevel.ERROR);
			return;
		}
		m_Registries.Insert(registry);
		m_aIndexes.Insert(m_iPrefabCount);
		m_iPrefabCount += registry.GetPrefabs().Count();
	}
}

// ---- the label: a filter of its own, and what the tab filters on
// (classes of our own instead of modded ones: a modded config class that does not repeat the game's
// BaseContainerProps attribute can no longer be read from the game's .conf files)
class SO_SvenskaObjektLabel : SCR_EditableEntityCoreLabelSetting
{
	protected ref SCR_UIInfo m_SO_Info = SCR_UIInfo.CreateInfo("Swedish Objects");

	override SCR_UIInfo GetInfo()
	{
		return m_SO_Info;
	}

	override EEditableEntityLabel GetLabelType()
	{
		return EEditableEntityLabel.SO_SVENSKA_OBJEKT;
	}

	override EEditableEntityLabelGroup GetLabelGroupType()
	{
		return EEditableEntityLabelGroup.CONTENT;
	}

	override bool GetFilterEnabled()
	{
		return true;
	}
}

[BaseContainerProps(configRoot: true)]
modded class SCR_EditableEntityCore
{
	override void Init()
	{
		if (m_EntityLabels)
		{
			bool found = false;
			foreach (SCR_EditableEntityCoreLabelSetting s : m_EntityLabels)
			{
				if (s && s.GetLabelType() == EEditableEntityLabel.SO_SVENSKA_OBJEKT)
					found = true;
			}
			if (!found)
			{
				SO_SvenskaObjektLabel label = new SO_SvenskaObjektLabel();
				m_EntityLabels.Insert(label);
			}
		}
		super.Init();
	}
}

// ---- the tab. The attribute lets the game save the player's filters when the browser closes.
[BaseContainerProps(), SCR_BaseContainerCustomTitleUIInfo("m_BrowserStateUIInfo")]
class SO_SvenskaObjektTab : SCR_EditorContentBrowserSaveStateDataUI
{
	void SO_Setup(string name, ResourceName icon)
	{
		m_BrowserStateUIInfo = SCR_UIInfo.CreateInfo(name, string.Empty, icon);
		SO_Reset();
	}

	void SO_Reset()
	{
		array<EEditableEntityLabel> labels = {EEditableEntityLabel.SO_SVENSKA_OBJEKT};
		SetLabels(labels);
		SetSearchString("");
	}
}

modded class SCR_ContentBrowserEditorComponent
{
	static const ResourceName SO_TAB_ICON = "{D60115A396FDC473}UI/Textures/Editor/ContentBrowser/ContentBrowser_Theme_Houses.edds";
	protected ref SO_SvenskaObjektTab m_SO_Tab;

	override void EOnEditorInit()
	{
		// Only Game Master's edit mode: the building mode keeps its own fixed set of tabs.
		SCR_EditorModeEntity mode = SCR_EditorModeEntity.Cast(GetOwner());
		if (mode && mode.GetModeType() == EEditorMode.EDIT && m_aContentBrowserTabStates && !m_SO_Tab)
		{
			m_SO_Tab = new SO_SvenskaObjektTab();
			m_SO_Tab.SO_Setup("Swedish Objects", SO_TAB_ICON);
			m_aContentBrowserTabStates.Insert(m_SO_Tab);
		}
		super.EOnEditorInit();

		// The player's saved filters are loaded into all tabs; ours always starts with our objects.
		if (m_SO_Tab)
			m_SO_Tab.SO_Reset();
	}

	int SO_GetTabIndex()
	{
		if (!m_SO_Tab)
			return -1;
		return m_aContentBrowserTabStates.Find(m_SO_Tab);
	}
}
