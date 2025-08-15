import discord
from discord.ext import commands
import random
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Bot setup
intents = discord.Intents.default()
intents.message_content = True  # Required to read message content
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    """Called when the bot is ready"""
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} servers')
    
    # Generate invite link
    invite_link = discord.utils.oauth_url(
        bot.user.id,
        permissions=discord.Permissions(
            send_messages=True,
            read_message_history=True,
            embed_links=True,
            manage_messages=True,
            # use_slash_commands=True
        ),
        scopes=['bot', 'applications.commands']
    )
    print(f'Invite link: {invite_link}')

@bot.event
async def on_message(message):
    """Called whenever a message is sent"""
    # Don't respond to bot messages
    if message.author == bot.user:
        return
    
    # Simple auto-responses
    if 'hello' in message.content.lower():
        await message.channel.send(f'Hello {message.author.mention}!')
    
    # This line is important - it allows commands to work
    await bot.process_commands(message)

@bot.command(name='ping')
async def ping(ctx):
    """Simple ping command"""
    await ctx.send('Pong!')

@bot.command(name='hello')
async def hello(ctx):
    """Say hello to the user"""
    await ctx.send(f'Hello {ctx.author.mention}!')

@bot.command(name='roll')
async def roll_dice(ctx, sides: int = 6):
    """Roll a dice with specified number of sides (default 6)"""
    if sides < 1:
        await ctx.send('Number of sides must be at least 1!')
        return
    
    result = random.randint(1, sides)
    await ctx.send(f'🎲 You rolled a {result}!')

@bot.command(name='flip')
async def flip_coin(ctx):
    """Flip a coin"""
    result = random.choice(['Heads', 'Tails'])
    await ctx.send(f'🪙 {result}!')

@bot.command(name='echo')
async def echo(ctx, *, message):
    """Echo back what the user said"""
    await ctx.send(message)

@bot.command(name='userinfo')
async def user_info(ctx, member: discord.Member = None):
    """Get info about a user"""
    if member is None:
        member = ctx.author
    
    embed = discord.Embed(title=f"User Info: {member.display_name}", color=0x00ff00)
    embed.add_field(name="Username", value=member.name, inline=True)
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Joined Server", value=member.joined_at.strftime("%Y-%m-%d"), inline=True)
    embed.set_thumbnail(url=member.avatar.url if member.avatar else None)
    
    await ctx.send(embed=embed)


@bot.command(name='choose')
async def choose(ctx, *choices):
    """Choose randomly from given options"""
    if not choices:
        await ctx.send('Please provide some choices!')
        return
    
    choice = random.choice(choices)
    await ctx.send(f'I choose: **{choice}**')


# Error handling
@bot.event
async def on_command_error(ctx, error):
    """Handle command errors"""
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("Command not found! Use `!help` to see available commands.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"Missing required argument: {error.param}")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("You don't have permission to use this command!")
    else:
        await ctx.send(f"An error occurred: {error}")



# Custom help command
@bot.command(name='commands')
async def show_commands(ctx):
    """Show all available commands"""
    embed = discord.Embed(title="Bot Commands", color=0x00ff00)
    embed.add_field(name="!ping", value="Check if bot is responsive", inline=False)
    embed.add_field(name="!hello", value="Say hello", inline=False)
    embed.add_field(name="!roll [sides]", value="Roll a dice (default 6 sides)", inline=False)
    embed.add_field(name="!flip", value="Flip a coin", inline=False)
    embed.add_field(name="!echo <message>", value="Echo your message", inline=False)
    embed.add_field(name="!choose <option1> <option2> ...", value="Choose from options", inline=False)
    embed.add_field(name="!userinfo [@user]", value="Get user information", inline=False)
    embed.add_field(name="!serverinfo", value="Get server information", inline=False)
    embed.add_field(name="!say <message>", value="Make bot say something (requires permissions)", inline=False)
    
    await ctx.send(embed=embed)

# Run the bot
# Get token from environment variable
TOKEN = os.getenv('DISCORD_TOKEN')

if TOKEN is None:
    print("Error: DISCORD_TOKEN not found in environment variables!")
    print("Make sure you have a .env file with DISCORD_TOKEN=your_token_here")
    exit(1)

bot.run(TOKEN)