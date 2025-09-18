import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime

class SensitivityCog(commands.Cog):
    """感度計算・換算機能Cog"""
    
    def __init__(self, bot):
        self.bot = bot
        
        # ゲームごとのyaw値
        self.GAME_YAW_VALUES = {
            # VALORANT系
            'valorant': 0.07,
            'pubg': 0.07,
            
            # CS系 / Source系
            'csgo': 0.022,
            'cs:go': 0.022,  # エイリアス
            'cs2': 0.022,
            'counter-strike': 0.022,
            'quake': 0.022,
            'source': 0.022,
            'tf2': 0.022,
            'team fortress 2': 0.022,
            
            # Apex系
            'apex': 0.022,
            'apex legends': 0.022,
            'titanfall': 0.022,
            'titanfall 2': 0.022,
            
            # その他の人気FPS
            'overwatch': 0.0066,
            'overwatch 2': 0.0066,
            'ow': 0.0066,
            'ow2': 0.0066,
            'rainbow six siege': 0.00573,
            'r6s': 0.00573,
            'siege': 0.00573,
            'fortnite': 0.005555,
            'fn': 0.005555
        }
        
        # ゲーム名の表示用フォーマット
        self.game_display_names = {
            'valorant': 'VALORANT',
            'csgo': 'CS:GO',
            'cs:go': 'CS:GO',
            'cs2': 'CS2',
            'counter-strike': 'Counter-Strike',
            'apex': 'Apex Legends',
            'apex legends': 'Apex Legends',
            'titanfall': 'Titanfall',
            'titanfall 2': 'Titanfall 2',
            'overwatch': 'Overwatch',
            'overwatch 2': 'Overwatch 2',
            'ow': 'Overwatch',
            'ow2': 'Overwatch 2',
            'rainbow six siege': 'Rainbow Six Siege',
            'r6s': 'Rainbow Six Siege',
            'siege': 'Rainbow Six Siege',
            'fortnite': 'Fortnite',
            'fn': 'Fortnite',
            'pubg': 'PUBG',
            'quake': 'Quake',
            'source': 'Source Engine',
            'tf2': 'Team Fortress 2',
            'team fortress 2': 'Team Fortress 2'
        }
    
    async def cog_load(self):
        """Cog読み込み時の処理"""
        print("🎯 SensitivityCog が読み込まれました")
    
    def calculate_cm_per_360(self, dpi: int, sensitivity: float, yaw: float) -> float:
        """
        cm/360を計算する関数
        
        Args:
            dpi (int): マウスのDPI
            sensitivity (float): ゲーム内感度
            yaw (float): ゲーム固有のyaw値
        
        Returns:
            float: cm/360の値
        """
        return (360 / (dpi * sensitivity * yaw)) * 2.54

    def convert_sens(self, dpi: int, sens_from: float, yaw_from: float, yaw_to: float) -> tuple[float, float]:
        """
        ゲーム間の感度換算を行う関数
        
        Args:
            dpi (int): マウスのDPI
            sens_from (float): 変換元の感度
            yaw_from (float): 変換元ゲームのyaw値
            yaw_to (float): 変換先ゲームのyaw値
        
        Returns:
            tuple[float, float]: (変換後の感度, cm/360の値)
        """
        # まずcm/360を計算
        cm = (360 / (dpi * sens_from * yaw_from)) * 2.54
        # 同じcm/360になる変換先ゲームの感度を計算
        sens_to = 360 / ((cm / 2.54) * dpi * yaw_to)
        return round(sens_to, 3), round(cm, 2)
    
    def get_game_choices(self) -> list[app_commands.Choice[str]]:
        """ゲーム選択肢を返す"""
        return [
            app_commands.Choice(name="VALORANT", value="valorant"),
            app_commands.Choice(name="CS:GO / CS2", value="csgo"),
            app_commands.Choice(name="Apex Legends", value="apex"),
            app_commands.Choice(name="Overwatch 2", value="overwatch 2"),
            app_commands.Choice(name="Rainbow Six Siege", value="r6s"),
            app_commands.Choice(name="PUBG", value="pubg"),
            app_commands.Choice(name="Fortnite", value="fortnite"),
            app_commands.Choice(name="Quake / Source系", value="quake"),
            app_commands.Choice(name="Team Fortress 2", value="tf2"),
            app_commands.Choice(name="Titanfall 2", value="titanfall 2")
        ]
    
    @app_commands.command(name="sens", description="ゲーム感度からcm/360を計算します")
    @app_commands.describe(
        dpi="マウスのDPI値",
        sensitivity="ゲーム内感度",
        game="ゲーム名"
    )
    async def sens_command(
        self, 
        interaction: discord.Interaction, 
        dpi: int, 
        sensitivity: float, 
        game: str = "valorant"
    ):
        """感度計算スラッシュコマンド"""
        
        # ゲーム名を小文字に変換
        game_lower = game.lower()
        
        # ゲームが対応しているかチェック
        if game_lower not in self.GAME_YAW_VALUES:
            available_games = ", ".join(self.GAME_YAW_VALUES.keys())
            embed = discord.Embed(
                title="❌ エラー",
                description=f"サポートされていないゲームです。\n対応ゲーム: {available_games}",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # DPIと感度の値をチェック
        if dpi <= 0:
            embed = discord.Embed(
                title="❌ エラー",
                description="DPIは正の整数で入力してください。",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        if sensitivity <= 0:
            embed = discord.Embed(
                title="❌ エラー",
                description="感度は正の数値で入力してください。",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # cm/360を計算
        yaw = self.GAME_YAW_VALUES[game_lower]
        cm_per_360 = self.calculate_cm_per_360(dpi, sensitivity, yaw)
        
        game_display = self.game_display_names.get(game_lower, game.upper())
        
        # 結果をEmbedで表示
        embed = discord.Embed(
            title="🎯 感度計算結果",
            color=discord.Color.green()
        )
        
        embed.add_field(
            name="設定",
            value=f"**DPI:** {dpi}\n**感度:** {sensitivity}\n**ゲーム:** {game_display}",
            inline=True
        )
        
        embed.add_field(
            name="計算結果",
            value=f"**{cm_per_360:.1f} cm/360**",
            inline=True
        )
        
        # 計算式も表示
        embed.add_field(
            name="計算式",
            value=f"{dpi} DPI × {sensitivity} ({game_display}) = {cm_per_360:.1f} cm/360",
            inline=False
        )
        
        embed.set_footer(text="ValorantBot | 感度計算機能")
        embed.timestamp = datetime.now()
        
        await interaction.response.send_message(embed=embed)

    @sens_command.autocomplete('game')
    async def sens_game_autocomplete(
        self,
        interaction: discord.Interaction,
        current: str,
    ) -> list[app_commands.Choice[str]]:
        """ゲーム名のオートコンプリート"""
        choices = self.get_game_choices()
        return [
            choice for choice in choices
            if current.lower() in choice.name.lower()
        ][:25]  # Discordの制限により最大25個

    @app_commands.command(name="convert", description="ゲーム間で感度を換算します")
    @app_commands.describe(
        dpi="マウスのDPI値",
        sensitivity="現在の感度",
        game_from="変換元のゲーム",
        game_to="変換先のゲーム"
    )
    async def convert_command(
        self,
        interaction: discord.Interaction,
        dpi: int,
        sensitivity: float,
        game_from: str,
        game_to: str
    ):
        """感度換算スラッシュコマンド"""
        
        # ゲーム名を小文字に変換
        game_from_lower = game_from.lower()
        game_to_lower = game_to.lower()
        
        # ゲームが対応しているかチェック
        if game_from_lower not in self.GAME_YAW_VALUES:
            available_games = ", ".join(self.GAME_YAW_VALUES.keys())
            embed = discord.Embed(
                title="❌ エラー",
                description=f"変換元ゲームがサポートされていません。\n対応ゲーム: {available_games}",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        if game_to_lower not in self.GAME_YAW_VALUES:
            available_games = ", ".join(self.GAME_YAW_VALUES.keys())
            embed = discord.Embed(
                title="❌ エラー",
                description=f"変換先ゲームがサポートされていません。\n対応ゲーム: {available_games}",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # DPIと感度の値をチェック
        if dpi <= 0:
            embed = discord.Embed(
                title="❌ エラー",
                description="DPIは正の整数で入力してください。",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        if sensitivity <= 0:
            embed = discord.Embed(
                title="❌ エラー",
                description="感度は正の数値で入力してください。",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # 同じゲーム間の変換をチェック
        if game_from_lower == game_to_lower:
            embed = discord.Embed(
                title="❌ エラー",
                description="同じゲーム間では変換する必要がありません。",
                color=discord.Color.red()
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        # yaw値を取得
        yaw_from = self.GAME_YAW_VALUES[game_from_lower]
        yaw_to = self.GAME_YAW_VALUES[game_to_lower]
        
        # 感度換算を実行
        sens_to, cm = self.convert_sens(dpi, sensitivity, yaw_from, yaw_to)
        
        game_from_display = self.game_display_names.get(game_from_lower, game_from.upper())
        game_to_display = self.game_display_names.get(game_to_lower, game_to.upper())
        
        # 結果をEmbedで表示
        embed = discord.Embed(
            title="🔄 感度換算結果",
            color=discord.Color.blue()
        )
        
        embed.add_field(
            name="変換元",
            value=f"**{game_from_display}**\n{dpi} DPI × {sensitivity}",
            inline=True
        )
        
        embed.add_field(
            name="変換先",
            value=f"**{game_to_display}**\n{dpi} DPI × **{sens_to}**",
            inline=True
        )
        
        embed.add_field(
            name="共通のcm/360",
            value=f"**{cm} cm/360**",
            inline=False
        )
        
        # 変換式も表示
        embed.add_field(
            name="変換結果",
            value=f"{game_from_display} {sensitivity} → {game_to_display} **{sens_to}** ({cm} cm/360)",
            inline=False
        )
        
        embed.set_footer(text="ValorantBot | 感度換算機能")
        embed.timestamp = datetime.now()
        
        await interaction.response.send_message(embed=embed)

    @convert_command.autocomplete('game_from')
    async def convert_game_from_autocomplete(
        self,
        interaction: discord.Interaction,
        current: str,
    ) -> list[app_commands.Choice[str]]:
        """変換元ゲーム名のオートコンプリート"""
        choices = self.get_game_choices()
        return [
            choice for choice in choices
            if current.lower() in choice.name.lower()
        ][:25]

    @convert_command.autocomplete('game_to')
    async def convert_game_to_autocomplete(
        self,
        interaction: discord.Interaction,
        current: str,
    ) -> list[app_commands.Choice[str]]:
        """変換先ゲーム名のオートコンプリート"""
        choices = self.get_game_choices()
        return [
            choice for choice in choices
            if current.lower() in choice.name.lower()
        ][:25]

async def setup(bot):
    """Cog setup関数"""
    await bot.add_cog(SensitivityCog(bot))
